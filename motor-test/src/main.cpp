// 전표 박스 서보 시험 프로그램 (카메라 없이 서보 3개, 빛 센서 2개, 조명만 씁니다)
// 전원: 서보는 5V 어댑터, 보드는 PC USB. 어댑터의 5V를 보드 5V 핀에 연결하지 말고 GND만 서로 잇습니다.
// 시리얼 모니터에 ? 를 치면 명령 목록이 나옵니다.
#include <Arduino.h>
#include <Preferences.h>
#include <esp_timer.h>

constexpr uint8_t LIGHT = 48, EYE[2] = {1, 2};          // light sensors: 0 = a slip stands in a tray, 1 = a slip slides out below the trays
constexpr float SHAFT_SPEED = 450, ARM_SPEED = 80, TRY_SPEED = 45;   // degrees per second
constexpr int TICK_MS = 20, FOLLOW_MS = 120;              // one servo pulse, time a servo needs to catch up after a move
constexpr int LAND_MS = 400, STILL_MS = 500, SLIDE_MS = 800, LIGHT_MS = 1200;   // slip comes to rest, arm stops shaking, slip slides into the bin, light on
constexpr uint32_t LIGHT_LIMIT_MS = 20000;               // left on for minutes, the strip gets hot enough to soften glue and foam board
constexpr int START_MS = 2000, LOOK_MS = 600, JAM_MS = 5000;   // slip lies still before the start, wait at an open tray, longest way out of a tray
constexpr float SHADE = 1.8;                              // a beam counts as covered when the sensor is this much darker than without paper
constexpr float NEAR_SHUT = 5;                            // a shaft this close to its shut angle counts as shut

struct Settings {                       // all angles in degrees from the middle of the servo
  float shut[2] = {0, 0};               // shafts: flat side up
  float tray[4] = {-90, 90, -90, 90};   // shaft 1 opens tray 1 (rear) and 2, shaft 2 opens tray 3 and 4 (front)
  float photo[3] = {34.3, 0.5, -34.5};  // arm: 0 = square to the plate, + = up
  float hide = -53;
  int8_t dir[3] = {1, 1, 1};
  float clear[2] = {0, 0};              // sensors without paper, 0 = not measured yet
} cfg;
Preferences prefs;
bool halted = false, seenPaper = false;   // seenPaper: a slip crossed the lower beam during a watched move
unsigned slips = 0;

// both USB-C ports of the board work: Serial is OTG, Serial0 is TTL
void say(const char *format, ...) {
  char text[800];
  va_list list;
  va_start(list, format);
  vsnprintf(text, sizeof text, format, list);
  va_end(list);
  Serial0.println(text);
  if (Serial.isPlugged()) Serial.println(text);
}
int readKey() { return Serial.available() ? Serial.read() : Serial0.available() ? Serial0.read() : -1; }
bool stopAsked() {
  const int key = readKey();
  if (key == 'x' || key == 'X') halted = true;
  return halted;
}
bool pause(uint32_t ms) {
  for (uint32_t from = millis(); millis() - from < ms; delay(5)) if (stopAsked()) return false;
  return true;
}
// goes out by itself, also when the rest of the program hangs
esp_timer_handle_t lightOut;
void light(bool on) {
  esp_timer_stop(lightOut);
  digitalWrite(LIGHT, on);
  if (on) esp_timer_start_once(lightOut, LIGHT_LIMIT_MS * 1000ULL);
}
void save() { prefs.putBytes("servo1", &cfg, sizeof cfg); }

// Each sensor hangs between its pin and GND, the pull-up of the pin does the rest: more light = lower voltage. The result is its resistance in units of the pull-up.
float eye(int i, int n = 4) {
  uint32_t sum = 0;
  for (int k = 0; k < n; ++k) sum += analogReadMilliVolts(EYE[i]);
  const float mv = constrain(sum / float(n), 1.0f, 3200.0f);
  return mv / (3300 - mv);
}
bool covered(int i) { return eye(i) > SHADE * cfg.clear[i]; }

struct Servo {
  // The core puts all three on the first free timer (0), whatever the channel. So the final program has to give the camera another one: LEDC_TIMER_3, LEDC_CHANNEL_7.
  uint8_t pin, channel;
  const char *name;
  int8_t &dir;
  float at = 0;                         // last angle that was sent
  bool on = false;

  void send(float deg) {
    at = constrain(deg, -90.0f, 90.0f);
    const float us = 1450 + dir * at * (950 / 90.0f);      // 500 to 2400 microseconds for 180 degrees
    ledcWrite(pin, lround(us * 16384 / 20000));            // 14 bits, 50 pulses per second
    on = true;
  }
  void off() { ledcWrite(pin, 0); on = false; }
  // Goes there evenly. After power-on nobody knows where the servo stands, so its first move is a jump. watch = true: notice paper in the lower beam on the way.
  bool to(float deg, float speed, bool watch = false) {
    if (halted) return false;
    deg = constrain(deg, -90.0f, 90.0f);
    if (!on) { send(deg); return pause(600); }
    const float from = at;
    const int ticks = ceilf(fabsf(deg - from) / speed * 1000 / TICK_MS);
    for (int i = 1; i <= ticks; ++i) {
      if (stopAsked()) return false;
      send(from + (deg - from) * i / ticks);
      for (uint32_t t = millis(); millis() - t < TICK_MS; delay(2)) if (watch && covered(1)) seenPaper = true;
    }
    for (uint32_t t = millis(); millis() - t < FOLLOW_MS; delay(2)) { if (stopAsked()) return false; if (watch && covered(1)) seenPaper = true; }
    return true;
  }
};
Servo shaft[2] = {{21, 4, "서보 1(1·2번 칸)", cfg.dir[0]}, {47, 5, "서보 2(3·4번 칸)", cfg.dir[1]}};
Servo arm{14, 6, "서보 3(사진 팔)", cfg.dir[2]};
Servo &servo(int i) { return i < 2 ? shaft[i] : arm; }

bool isShut(int k) { return shaft[k].on && fabsf(shaft[k].at - cfg.shut[k]) < NEAR_SHUT; }
// only the program keeps the two shafts from opening together, so every way to open a tray goes through here
bool shutAll() {
  for (int k = 0; k < 2; ++k) if (!isShut(k) && !shaft[k].to(cfg.shut[k], SHAFT_SPEED)) return false;
  return true;
}
bool openTray(int i) {                                     // i = 0..3
  seenPaper = false;
  return shutAll() && shaft[i / 2].to(cfg.tray[i], SHAFT_SPEED, cfg.clear[1] > 0);
}
bool armTo(float deg) { return arm.to(deg, ARM_SPEED); }
bool ready() { return shutAll() && armTo(cfg.photo[0]); }

bool shot(int n) {
  if (!pause(STILL_MS)) return false;
  say("  %d번 사진 자리", n);
  light(true);
  const bool ok = pause(LIGHT_MS);
  light(false);
  return ok;
}
// a slip lies on the arm: stop at the three heights, let it slide off, come back
bool handleSlip() {
  if (!pause(LAND_MS)) return false;
  for (int i = 0; i < 3; ++i) if (!armTo(cfg.photo[i]) || !shot(i + 1)) return false;
  if (!armTo(cfg.hide) || !pause(SLIDE_MS) || !armTo(cfg.photo[0])) return false;
  say("%u번째 전표 끝", ++slips);
  return true;
}
bool eyesReady() {
  if (!cfg.clear[0]) say("먼저 칸을 비우고 c 로 빛 센서의 기준을 잡으세요.");
  return cfg.clear[0];
}
// A tray is open. Did a slip come, and is all of it through?
enum Look { EMPTY, PASSED, HALT };
Look look() {
  for (uint32_t from = millis(); !seenPaper && !covered(1); delay(5)) {
    if (stopAsked()) return HALT;
    if (millis() - from > LOOK_MS) return EMPTY;
  }
  uint32_t from = millis(), clear = from;
  while (millis() - clear < 100) {
    if (stopAsked()) return HALT;
    if (covered(1)) clear = millis();
    if (millis() - from > JAM_MS) { say("전표가 칸을 빠져나오다 멈췄습니다. 칸을 연 채로 멈춥니다."); halted = true; return HALT; }
    delay(5);
  }
  return PASSED;
}
// Opens one tray, waits for its slip and shuts it. A slip that is put in while the tray is closing can get caught by the closing piece.
// The lower beam shows it, and then the same tray opens once more instead of the next one.
Look visit(int i) {
  if (!openTray(i)) return HALT;
  Look what = look();
  while (what != HALT) {
    Servo &s = shaft[i / 2];
    seenPaper = false;
    if (!s.to(cfg.shut[i / 2], SHAFT_SPEED, true)) return HALT;
    if (seenPaper) what = PASSED;
    if (!covered(1)) return what;
    if (!s.to(cfg.tray[i], SHAFT_SPEED)) return HALT;
    seenPaper = true;
    what = look();
  }
  return what;
}
// Starts by itself when a slip stands in any tray. The box does not know which one, so it opens one tray after the other.
bool runAuto() {
  if (!eyesReady()) return true;
  if (!ready()) return false;
  say("팔 위가 비었는지 보고, 전표를 아무 칸에나 꽂으세요. x 를 치면 끝납니다.");
  int i = 0;
  for (uint32_t seen = 0;; delay(5)) {
    if (stopAsked()) return false;
    if (!covered(0)) { seen = 0; continue; }
    if (!seen) seen = millis();
    if (millis() - seen < START_MS) continue;
    for (int empty = 0; covered(0); i = (i + 1) % 4) {
      const Look what = visit(i);
      if (what == HALT) return false;
      if (what == PASSED) {
        say("%d번 칸에서 한 장이 내려왔습니다.", i + 1);
        if (!handleSlip()) return false;
        empty = 0;
      } else if (++empty > 8) {
        say("칸에 무언가 있는데 내려오지 않습니다. 전표가 걸렸는지, 빛 센서가 어긋났는지 보세요.");
        return false;
      }
    }
    seen = 0;
  }
}
bool repeatTrays() {
  for (int n = 1; n <= 5; ++n) {
    say("칸 %d / 5", n);
    for (int i = 0; i < 4; ++i) if (!openTray(i) || !pause(400) || !shutAll() || !pause(300)) return false;
  }
  say("네 칸이 모두 막혀 있는지 보세요.");
  return true;
}
bool repeatArm() {
  for (int i = 1; i <= 20; ++i) {
    say("팔 %d / 20", i);
    if (!armTo(cfg.photo[2]) || !armTo(cfg.hide) || !armTo(cfg.photo[0])) return false;
  }
  if (!armTo(cfg.photo[1])) return false;
  say("팔이 2번 선에 그대로 있는지 보세요.");
  return true;
}
// before anything is glued on: does the servo turn far enough?
bool sweep(int i) {
  Servo &s = servo(i);
  say("%s: 한쪽 끝에서 다른 쪽 끝까지 천천히 돕니다. 160도보다 적게 돌면 쓰지 마세요.", s.name);
  return s.to(0, TRY_SPEED) && s.to(-90, TRY_SPEED) && pause(800) && s.to(90, TRY_SPEED) && pause(800) && s.to(0, TRY_SPEED);
}
void eyes(bool store) {
  const float now[2] = {eye(0, 64), eye(1, 64)};
  if (store) { cfg.clear[0] = now[0]; cfg.clear[1] = now[1]; save(); say("전표가 없을 때의 밝기로 저장했습니다."); }
  const char *name[2] = {"빛 센서 1(칸)", "빛 센서 2(출구)"};
  for (int i = 0; i < 2; ++i) say("%s: 지금 %.3f, 기준 %.3f, %s", name[i], now[i], cfg.clear[i], !cfg.clear[i] ? "기준 없음" : now[i] > SHADE * cfg.clear[i] ? "가려짐" : "비어 있음");
}

void help() {
  say("\n전표 박스 서보 시험. 움직이는 중에 x 를 치면 멈춥니다.\n"
      " w1 w2 w3 그 서보가 얼마나 도는지 보기. 아무것도 붙이기 전에 먼저 합니다\n"
      " z1 z2 z3 그 서보를 한가운데로. 이 상태에서 축과 팔을 붙입니다");
  say(" 1+ 1-    서보 1을 5도. 1+2 처럼 각도를 붙여도 됩니다. 2+ 2- 3+ 3- 도 같습니다\n"
      " r1 r2 r3 그 서보가 반대로 돌 때 방향 뒤집기\n"
      " h        네 칸을 모두 닫고 팔을 1번 사진 높이로");
  say(" n1 ~ n4  그 칸만 열기. 1번이 맨 뒤, 4번이 맨 앞     n0  모두 닫기\n"
      " m1 ~ m4  지금 각도를 그 칸이 열린 자리로 저장       k1 k2  지금 각도를 그 축의 닫힌 자리로 저장");
  say(" p1 p2 p3 팔을 사진 높이로     p0  팔 숨기기\n"
      " s1 s2 s3 지금 각도를 그 사진 높이로 저장            s0  숨는 자리로 저장");
  say(" c        칸을 비우고 빛 센서의 기준 잡기          b  빛 센서 값 보기\n"
      " a        팔 위의 전표 한 장 처리                  g  자동: 꽂으면 스스로 시작");
  say(" t1 t2    칸 5번, 팔 20번 되풀이                   l  조명 켜고 끄기(20초 뒤 저절로 꺼짐)\n"
      " o        서보 힘 빼기                             i  지금 값 보기     d  각도를 처음 값으로");
}
void info() {
  for (int i = 0; i < 3; ++i) say("%s: %s%.1f도, 방향 %d", servo(i).name, servo(i).on ? "" : "힘 빠짐, 마지막 ", servo(i).at, cfg.dir[i]);
  say("닫힌 자리 %.1f / %.1f도, 열린 자리 %.1f / %.1f / %.1f / %.1f도", cfg.shut[0], cfg.shut[1], cfg.tray[0], cfg.tray[1], cfg.tray[2], cfg.tray[3]);
  say("사진 높이 %.1f / %.1f / %.1f도, 숨는 자리 %.1f도", cfg.photo[0], cfg.photo[1], cfg.photo[2], cfg.hide);
  eyes(false);
}
bool jog(int i, const String &line) {
  if (line[1] != '+' && line[1] != '-') { help(); return true; }
  Servo &s = servo(i);
  if (!s.on) { say("먼저 z%d 로 가운데로 보내세요.", i + 1); return true; }
  if (i < 2 && !isShut(1 - i) && shaft[1 - i].on) { say("다른 축이 열려 있습니다. n0 으로 먼저 닫으세요."); return true; }
  const float deg = constrain(line.length() > 2 ? line.substring(2).toFloat() : 5.0f, 0.0f, 90.0f);
  const bool ok = s.to(s.at + (line[1] == '-' ? -deg : deg), TRY_SPEED);
  say("%s: %.1f도", s.name, s.at);
  return ok;
}
// refuses angles that cannot be right, for example a tray stored on the wrong side
void store(float &place, float value, bool ok) {
  if (!ok) { say("순서나 방향이 맞지 않습니다. 저장하지 않았습니다."); return; }
  place = value;
  save();
  say("저장했습니다.");
  info();
}
void run(String line) {
  line.trim();
  line.toLowerCase();
  if (!line.length() || line == "x") return;
  halted = false;
  const char c = line[0];
  const int n = line.length() > 1 ? line[1] - '0' : -1;
  bool ok = true;
  if (c >= '1' && c <= '3') ok = jog(c - '1', line);
  else if (c == 'w' && n >= 1 && n <= 3) ok = sweep(n - 1);
  else if (c == 'z' && n >= 1 && n <= 3) ok = servo(n - 1).to(0, TRY_SPEED);
  else if (c == 'r' && n >= 1 && n <= 3) {
    cfg.dir[n - 1] *= -1;
    save();
    say("서보 %d 방향을 뒤집었습니다.", n);
    if (servo(n - 1).on) ok = servo(n - 1).to(0, TRY_SPEED);
  } else if (c == 'h') ok = ready();
  else if (c == 'n' && n >= 0 && n <= 4) { ok = n ? openTray(n - 1) : shutAll(); if (n && ok) say("%d번 칸만 열렸습니다. n0 = 닫기", n); }
  else if (c == 'm' && n >= 1 && n <= 4) { const float a = shaft[(n - 1) / 2].at, d = a - cfg.shut[(n - 1) / 2]; store(cfg.tray[n - 1], a, shaft[(n - 1) / 2].on && (n % 2 ? d < -60 : d > 60)); }
  else if (c == 'k' && (n == 1 || n == 2)) store(cfg.shut[n - 1], shaft[n - 1].at, shaft[n - 1].on && fabsf(shaft[n - 1].at) < 30);
  else if (c == 'p' && n >= 0 && n <= 3) ok = armTo(n ? cfg.photo[n - 1] : cfg.hide);
  else if (c == 's' && n >= 1 && n <= 3) store(cfg.photo[n - 1], arm.at, arm.on && (n == 1 || arm.at < cfg.photo[n - 2]) && arm.at > (n == 3 ? cfg.hide : cfg.photo[n]));
  else if (line == "s0") store(cfg.hide, arm.at, arm.on && arm.at < cfg.photo[2]);
  else if (c == 'a') ok = handleSlip();
  else if (c == 'g') ok = runAuto();
  else if (c == 'c') eyes(true);
  else if (c == 'b') eyes(false);
  else if (line == "t1") ok = repeatTrays();
  else if (line == "t2") ok = repeatArm();
  else if (c == 'l') light(!digitalRead(LIGHT));
  else if (c == 'o') for (int i = 0; i < 3; ++i) servo(i).off();
  else if (c == 'i') info();
  else if (c == 'd') {
    const Settings old = cfg;                              // directions and light belong to the wiring and stay
    cfg = Settings();
    for (int i = 0; i < 3; ++i) cfg.dir[i] = old.dir[i];
    for (int i = 0; i < 2; ++i) cfg.clear[i] = old.clear[i];
    save();
    say("각도를 처음 값으로 되돌렸습니다. 서보 방향은 그대로입니다.");
  }
  else help();
  if (!ok) { light(false); say("멈췄습니다."); }
}

void setup() {
  for (int i = 0; i < 3; ++i) { ledcAttachChannel(servo(i).pin, 50, 14, servo(i).channel); servo(i).off(); }   // no pulses yet: the servos stay limp
  pinMode(LIGHT, OUTPUT);
  digitalWrite(LIGHT, LOW);
  const esp_timer_create_args_t lightTimer = {.callback = [](void *) { digitalWrite(LIGHT, LOW); }, .name = "light"};
  esp_timer_create(&lightTimer, &lightOut);
  for (uint8_t p : EYE) { analogReadMilliVolts(p); gpio_pullup_en(gpio_num_t(p)); }   // the first read sets the pin up without a pull-up
  Serial0.begin(115200);
  Serial.begin(115200);
  Serial.setTxTimeoutMs(20);
  prefs.begin("motortest", false);
  if (prefs.getBytesLength("servo1") == sizeof cfg) prefs.getBytes("servo1", &cfg, sizeof cfg);
  delay(1500);
  help();
  say("처음이면 w1, w2, w3 으로 서보가 충분히 도는지부터 확인하세요.");
}

void loop() {
  static String line;
  for (int key; (key = readKey()) >= 0;) {
    if (key == '\n' || key == '\r') { const String full = line; line = ""; run(full); }
    else if (line.length() < 20) line += char(key);
  }
  delay(5);
}
