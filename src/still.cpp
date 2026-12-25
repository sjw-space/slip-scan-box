#include <Arduino.h>
#include <WiFi.h>
#include <ESPmDNS.h>
#include <Preferences.h>
#include <esp_camera.h>
#include <esp_http_server.h>
#include <esp_rom_crc.h>
#include <lwip/sockets.h>
#include <mutex>
#include <driver/temperature_sensor.h>
#include "still_ui.h"
#if __has_include("wifi_local.h")
#include "wifi_local.h"
#endif
#ifndef WIFI_SSID
#error "Copy src/wifi_local.example.h to src/wifi_local.h and write the Wi-Fi name in it."
#endif

Preferences prefs;
bool ready=false;
static float peak=NAN;
static temperature_sensor_handle_t sensor=nullptr;
static float sample(){
  float t=NAN;
  if(!sensor || temperature_sensor_get_celsius(sensor,&t)!=ESP_OK) return NAN;
  if(isfinite(t) && (!isfinite(peak)||t>peak)) peak=t;
  return t;
}

static esp_err_t statusHandler(httpd_req_t *r){
  float t=sample();
  char out[96];
  if(!isfinite(t)) return httpd_resp_send_err(r,HTTPD_500_INTERNAL_SERVER_ERROR,"Temperature unavailable");
  snprintf(out,sizeof(out),"{\"chip\":%.1f,\"peak\":%.1f}",t,peak);
  httpd_resp_set_type(r,"application/json");
  httpd_resp_set_hdr(r,"Cache-Control","no-store");
  return httpd_resp_sendstr(r,out);
}

// OV5640 integration in sixteenths of a line, sampled just after frame receipt.
static float exposureMs(sensor_t *s){
  if(!s || s->id.PID!=0x5640) return -1;
  const int regs[]={0x3500,0x3501,0x3502,0x380c,0x380d,0x3034,0x3035,0x3036,0x3037,0x3108,0x3039};
  int v[11];
  for(int i=0;i<11;i++){
    v[i]=s->get_reg(s,regs[i],255);
    if(v[i]<0) return -1;
  }
  const float pre[]={1,1,2,3,4,1.5,6,2.5,8};
  int div=v[8]&15, bits=v[5]&15, sys=v[6]>>4;
  if(div>8 || (bits!=8 && bits!=10) || !sys || !v[7] || (v[10]&128)) return -1;
  float hz=float(s->xclk_freq_hz)*v[7]/pre[div]/sys/((v[8]&16)?2:1)*4/bits/(1<<(v[9]&3));
  float lines=((v[0]&15)*65536+v[1]*256+v[2])/16.f;
  return hz>0 ? lines*(v[3]*256+v[4])*1000/hz : -1;
}

static std::mutex cameraLock;
static camera_config_t cameraPins(){
  camera_config_t c{};
  c.pin_pwdn = c.pin_reset = -1;
  c.pin_xclk = 15;
  c.pin_sccb_sda = 4;
  c.pin_sccb_scl = 5;
  c.pin_vsync = 6;
  c.pin_href = 7;
  c.pin_pclk = 13;
  c.pin_d0 = 11;
  c.pin_d1 = 9;
  c.pin_d2 = 8;
  c.pin_d3 = 10;
  c.pin_d4 = 12;
  c.pin_d5 = 18;
  c.pin_d6 = 17;
  c.pin_d7 = 16;
  c.xclk_freq_hz = 20000000;
  c.ledc_timer = LEDC_TIMER_0;
  c.ledc_channel = LEDC_CHANNEL_0;
  c.pixel_format = PIXFORMAT_JPEG;

  return c;
}
#ifdef SCANNER_NATIVE_USB
static void streamUSB(framesize_t size){
  std::lock_guard<std::mutex> guard(cameraLock);
  auto c=cameraPins();
  c.frame_size=size;
  c.jpeg_quality=size==FRAMESIZE_QSXGA ? 4 : size==FRAMESIZE_UXGA ? 8 : 10;
  c.fb_count=2;
  c.grab_mode=CAMERA_GRAB_LATEST;
  c.fb_location=CAMERA_FB_IN_PSRAM;
  c.jpeg_buffer_size=size==FRAMESIZE_QSXGA ? 3*1024*1024 : 1024*1024;
  if(esp_camera_init(&c)!=ESP_OK){Serial.println("ERROR camera");return;}
  uint32_t started=millis();
  while(millis()-started<300000){
    auto f=esp_camera_fb_get();
    if(!f) break;
    Serial.printf("FRAME %u %.1f\n",f->len,sample());
    size_t n=Serial.write(f->buf,f->len);
    bool ok=n==f->len;
    esp_camera_fb_return(f);
    uint32_t sent=millis();
    while(!Serial.available() && millis()-sent<1800)delay(2);
    if(!ok || Serial.read()!='N')break;
  }
  auto s=esp_camera_sensor_get();
  if(s && s->id.PID==0x5640)s->set_reg(s,0x3008,0x40,0x40);
  esp_camera_deinit();
  Serial.println("END");
}
#endif
static esp_err_t capture(httpd_req_t *r){
  std::lock_guard<std::mutex> guard(cameraLock);
  auto fail=[r](const char *msg)->esp_err_t{
    if(r) return httpd_resp_send_err(r,HTTPD_500_INTERNAL_SERVER_ERROR,msg);
    Serial.printf("ERROR %s\n",msg);
    return ESP_FAIL;
  };
  char query[32]={}, q[8]={};
  int quality=4;
  if(r && httpd_req_get_url_query_str(r,query,sizeof(query))==ESP_OK &&
     httpd_query_key_value(query,"q",q,sizeof(q))==ESP_OK) quality=atoi(q);
  if(quality<4 || quality>20) return httpd_resp_send_err(r,HTTPD_400_BAD_REQUEST,"Quality 4-20");
  int skip=1;
  if(httpd_query_key_value(query,"skip",q,sizeof(q))==ESP_OK) skip=atoi(q);
  if(skip<0 || skip>4) return httpd_resp_send_err(r,HTTPD_400_BAD_REQUEST,"Skip 0-4");
  uint32_t start=millis();
  sample();
  auto c=cameraPins();
  c.frame_size = FRAMESIZE_QSXGA;

  c.jpeg_quality=quality;
  c.fb_count=1;
  c.fb_location=CAMERA_FB_IN_PSRAM;
  c.grab_mode=CAMERA_GRAB_WHEN_EMPTY;
  c.jpeg_buffer_size=3*1024*1024;
  esp_err_t err=esp_camera_init(&c);
  if(err!=ESP_OK) return fail(esp_err_to_name(err));
  sensor_t *s=esp_camera_sensor_get();
  const char *error=nullptr;
  size_t len=0;
  uint8_t *jpeg=nullptr;
  // Let automatic exposure and white balance settle before saving one frame.
  uint32_t initialized=millis(), received=0, copied=0;
  float exposure=-1;
  String frames;
  for(int i=0;i<=skip;i++){
    uint32_t before=millis();
    camera_fb_t *f=esp_camera_fb_get();
    received=millis();
    if(i) frames+=",";
    frames+=String(received-before);
    if(!f){error="Frame timeout. Try Q8 or Q12.";break;}
    if(i==skip){
      exposure=exposureMs(s);
      len=f->len;
      if(f->width!=2560 || f->height!=1920 || len<4 ||
         f->buf[0]!=255 || f->buf[1]!=216 || f->buf[len-2]!=255 || f->buf[len-1]!=217)
        error="Invalid JPEG. Try Q8 or Q12.";
      else {
        jpeg=(uint8_t*)ps_malloc(len);
        if(jpeg) memcpy(jpeg,f->buf,len);
        else error="PSRAM allocation failed";
      }
    }
    copied=millis();
    esp_camera_fb_return(f);
    sample();
  }
  // OV5640 SYSTEM CTRL0 software power down before releasing XCLK.
  bool standby=s && s->id.PID==0x5640 && s->set_reg(s,0x3008,0x40,0x40)==0;
  esp_err_t stopped=esp_camera_deinit();
  Serial.printf("Q%d %u bytes standby=%d deinit=%d chip=%.1f C\n",quality,len,standby,stopped,sample());
  if(error) return fail(error);
  if(!r){
    uint32_t crc=esp_rom_crc32_le(0,jpeg,len);
    Serial.printf("JPEG %u %lu %08lx\n",len,millis()-start,crc);
    Serial.write(jpeg,len);
    Serial.flush();
    free(jpeg);
    return ESP_OK;
  }
  char elapsed[16];
  uint32_t end=millis();
  snprintf(elapsed,sizeof(elapsed),"%lu",end-start);
  char timing[150];
  snprintf(timing,sizeof(timing),"{\"init\":%lu,\"frames\":[%s],\"copy\":%lu,\"stop\":%lu,\"exposure\":%.2f}",
           initialized-start,frames.c_str(),copied-received,end-copied,exposure);
  httpd_resp_set_hdr(r,"X-Timing",timing);
  httpd_resp_set_type(r,"image/jpeg");
  httpd_resp_set_hdr(r,"Cache-Control","no-store");
  httpd_resp_set_hdr(r,"X-Time",elapsed);
  httpd_resp_set_hdr(r,"X-Standby",standby && stopped==ESP_OK?"ok":"failed");
  int one=1;
  setsockopt(httpd_req_to_sockfd(r),IPPROTO_TCP,TCP_NODELAY,&one,sizeof(one));
  char signal[48];
  snprintf(signal,sizeof(signal),"RSSI=%d channel=%d",WiFi.RSSI(),WiFi.channel());
  httpd_resp_set_hdr(r,"X-Radio",signal);
  WiFi.setSleep(false);
  auto power=WiFi.getTxPower();
  bool near=WiFi.RSSI()>-40 && !strstr(query,"normal=1");
  if(near) WiFi.setTxPower(WIFI_POWER_8_5dBm);
  err=httpd_resp_send(r,(const char*)jpeg,len);
  if(near) WiFi.setTxPower(power);
  WiFi.setSleep(true);
  free(jpeg);
  return err;
}

static void startCameraServer(){
  httpd_config_t config=HTTPD_DEFAULT_CONFIG();
  config.stack_size=8192;
  config.lru_purge_enable=true;
  httpd_handle_t server=nullptr;
  ESP_ERROR_CHECK(httpd_start(&server,&config));
  httpd_uri_t uri{};
  uri.uri="/";
  uri.method=HTTP_GET;
  uri.handler=[](httpd_req_t *r){
    httpd_resp_set_type(r,"text/html; charset=utf-8");
    return httpd_resp_sendstr(r,page);
  };
  ESP_ERROR_CHECK(httpd_register_uri_handler(server,&uri));
  uri.uri="/temperature";
  uri.handler=statusHandler;
  ESP_ERROR_CHECK(httpd_register_uri_handler(server,&uri));
  uri.uri="/capture";
  uri.method=HTTP_POST;
  uri.handler=capture;
  ESP_ERROR_CHECK(httpd_register_uri_handler(server,&uri));
}

void setup(){
#ifdef SCANNER_NATIVE_USB
  Serial.setTxBufferSize(8192);
#endif
  Serial.begin(115200);
  temperature_sensor_config_t range=TEMPERATURE_SENSOR_CONFIG_DEFAULT(20,100);
  if(temperature_sensor_install(&range,&sensor)!=ESP_OK ||
     temperature_sensor_enable(sensor)!=ESP_OK) sensor=nullptr;
  sample();
  prefs.begin("scanner",false);
  WiFi.persistent(false);
  WiFi.mode(WIFI_STA);
  WiFi.setSleep(true);
  WiFi.setAutoReconnect(true);
  String key=prefs.getString("key","");
  if(key.length()) WiFi.begin(WIFI_SSID,key.c_str());
  Serial.println("READY");
  ready=true;
}
void loop(){
  delay(100);
  if(!ready) return;
  if(Serial.available()){
    String line=Serial.readStringUntil(10);
    line.trim();
#ifdef SCANNER_NATIVE_USB
    if(line=="LIVE"){streamUSB(FRAMESIZE_XGA); return;}
    if(line=="LIVE1600"){streamUSB(FRAMESIZE_UXGA); return;}
    if(line=="LIVE2560"){streamUSB(FRAMESIZE_QSXGA); return;}
#endif
    if(line=="SCANNER?"){
      Serial.println("S3-SCANNER PHOTO/1");
    } else if(line=="PHOTO"){
#ifdef SCANNER_NATIVE_USB
      capture(nullptr);
#else
      Serial.flush();
      Serial.updateBaudRate(3000000);
      capture(nullptr);
      Serial.flush();
      Serial.updateBaudRate(115200);
#endif
    }
    if(line.startsWith("SET ") && line.length()>=12){
      WiFi.disconnect();
      delay(200);
      WiFi.begin(WIFI_SSID,line.substring(4).c_str());
      for(int i=0;i<150 && !WiFi.isConnected();i++) delay(100);
      if(WiFi.isConnected()) prefs.putString("key",line.substring(4));
      else Serial.printf("JOIN FAILED %d\n",WiFi.status());
    }
  }
  static bool started=false;
  if(WiFi.isConnected() && !started){
    startCameraServer();
    if(MDNS.begin("scanner")) MDNS.addService("http","tcp",80);
    started=true;
    Serial.printf("IP=%s RSSI=%d\n", WiFi.localIP().toString().c_str(),WiFi.RSSI());
  }
}


