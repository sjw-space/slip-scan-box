import json, threading, webbrowser, sys, re, time
import struct, select, socket
from serial import Serial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from usb_photo import capture, comports

base=Path(__file__).resolve().parent
url="http://127.0.0.1:8765"
lock=threading.Lock()
def port():
    return next((p.device for p in comports() if (p.serial_number or "").upper()=="C4:9E:7E:01:5F:3C" and p.vid==0x303a),None)

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def reply(self,data,kind="application/json",status=200):
        if isinstance(data,dict): data=json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type",kind)
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Cross-Origin-Resource-Policy","same-origin")
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.headers.get("Host")!="127.0.0.1:8765": return self.reply({},status=403)
        if self.path=="/": return self.reply((base/"scanner.html").read_bytes(),"text/html; charset=utf-8")
        if self.path=="/status": return self.reply(dict(port=port(),busy=lock.locked()))
        if re.fullmatch(r"/scan-\d{8}-\d{6}\.jpg",self.path):
            p=base/"photos"/self.path[1:]
            if p.is_file() and not p.is_symlink(): return self.reply(p.read_bytes(),"image/jpeg")
        self.reply({},status=404)
    def stream(self,device):
        with Serial(device,115200,timeout=0) as s:
            s.rts=False
            time.sleep(.15)
            s.reset_input_buffer()
            for _ in range(3):
                s.write(b'SCANNER?\n')
                reply=bytearray()
                deadline=time.monotonic()+1
                while time.monotonic()<deadline:
                    reply.extend(s.read(s.in_waiting))
                    if b'S3-SCANNER PHOTO/1' in reply: break
                    time.sleep(.01)
                if b'S3-SCANNER PHOTO/1' in reply: break
            else: return self.reply(dict(error="usb"),status=503)
            mode=self.headers.get("X-Width","1024")
            s.write({"2560":b"LIVE2560\n","1600":b"LIVE1600\n"}.get(mode,b'LIVE\n'))
            self.send_response(200)
            self.send_header("Content-Type","application/octet-stream")
            self.send_header("Cache-Control","no-store")
            self.end_headers()
            buf=bytearray()
            try:
                while True:
                    deadline=time.monotonic()+8
                    header=None
                    while time.monotonic()<deadline:
                        buf.extend(s.read(s.in_waiting))
                        if not header:
                            if buf.startswith((b'END',b'ERROR')): return
                            header=re.search(rb'FRAME (\d+) ([\d.nan-]+)\r?\n',buf)
                            if header:
                                size=int(header[1])
                                temp=float(header[2])
                                del buf[:header.end()]
                        if header and len(buf)>=size: break
                        time.sleep(.002)
                    else: return
                    if not buf.startswith(b'\xff\xd8') or buf[size-2:size]!=b'\xff\xd9': return
                    if select.select([self.connection],[],[],0)[0] and not self.connection.recv(1,socket.MSG_PEEK):
                        return
                    self.wfile.write(struct.pack('>If',size,temp)+buf[:size])
                    del buf[:size]
                    s.write(b'N')
            except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):
                pass
            finally:
                s.write(b'X')
    def do_POST(self):
        if (self.path not in ("/capture","/live") or self.headers.get("Origin")!=url or
            self.headers.get("Host")!="127.0.0.1:8765" or self.headers.get("X-Scanner")!="1"):
            return self.reply({},status=403)
        if not lock.acquire(False): return self.reply(dict(error="busy"),status=409)
        try:
            device=port()
            if not device: return self.reply(dict(error="usb"),status=503)
            if self.path=="/live": return self.stream(device)
            result=capture(device,int(self.headers.get("X-Orientation","4")))
        except (SystemExit,Exception) as e:
            return self.reply(dict(error=str(e)),status=500)
        finally: lock.release()
        self.reply(result)

if __name__=="__main__":
    try: server=ThreadingHTTPServer(("127.0.0.1",8765),Handler)
    except OSError:
        webbrowser.open(url)
    else:
        if "--silent" not in sys.argv: webbrowser.open(url)
        server.serve_forever()
