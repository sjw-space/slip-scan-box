import time, zlib, re
from pathlib import Path
from serial import Serial
from serial.tools.list_ports import comports

def orient(buf, orientation):
    if orientation == 1:
        return
    if orientation not in (3, 4) or buf[:2] != b'\xff\xd8':
        raise ValueError("Invalid orientation or JPEG")
    # EXIF IFD0, one SHORT Orientation entry. Preserve compressed image data.
    marker = bytearray.fromhex('ffe1 0022 457869660000 49492a00 08000000 0100 1201 0300 01000000 00000000 00000000')
    marker[28] = orientation
    buf[2:2] = marker

def capture(required_port=None, orientation=1):
    ports = list(comports())
    native = [p for p in ports if (p.vid,p.pid)==(0x303a,0x1001)]
    if len(native)>1:
        raise SystemExit("Connect only one ESP32 USB Serial/JTAG device.")
    port = native[0].device if native else next((p.device for p in ports if p.serial_number=="5D16084303"), None)
    if required_port and (not native or port!=required_port): raise RuntimeError('Check USB-OTG')
    if not port:
        raise SystemExit("Connect the USB-OTG port using a data cable.")
    with Serial(port=None, baudrate=115200, timeout=0) as s:
        s.dtr=bool(native)
        s.rts=False
        s.port=port
        s.open()
        time.sleep(.15 if native else 1.5)
        s.reset_input_buffer()
        if native:
            s.write(b"SCANNER?\n")
            deadline=time.monotonic()+3
            reply=bytearray()
            while time.monotonic()<deadline:
                reply.extend(s.read(s.in_waiting))
                if b"S3-SCANNER PHOTO/1" in reply:
                    break
                time.sleep(.01)
            else:
                raise SystemExit("Scanner firmware did not respond. Check USB-OTG and reset the board.")
        print(port, "USB Serial/JTAG" if native else "UART (legacy still firmware)")
        start=time.monotonic()
        s.write(b"PHOTO\n")
        s.flush()
        if not native:
            time.sleep(.12)
            s.baudrate=3000000
        buf=bytearray()
        header=None
        while time.monotonic()-start<25:
            data=s.read(s.in_waiting)
            if not data:
                time.sleep(.002)
                continue
            buf.extend(data)
            if not header:
                header=re.search(rb"JPEG (\d+) (\d+) ([0-9a-fA-F]+)\r?\n",buf)
                if not header:
                    if b'ERROR ' in buf: raise SystemExit(buf[-120:])
                    continue
                temp=re.search(rb'chip=([0-9]+[.][0-9]+)',buf[:header.start()])
                size,ms,crc=header.groups()
                size=int(size)
                first=time.monotonic()
                del buf[:header.end()]
            if len(buf)>=size: break
        end=time.monotonic()
        if not header or len(buf)!=size or zlib.crc32(buf)!=int(crc,16) or not buf.endswith(b'\xff\xd9'):
            raise SystemExit(f"USB transfer failed ({len(buf)} bytes), retry.")
        orient(buf, orientation)
        folder=Path(__file__).resolve().parent/'photos'
        folder.mkdir(exist_ok=True)
        path=folder/time.strftime('scan-%Y%m%d-%H%M%S.jpg')
        with path.open('xb') as f: f.write(buf)
        return dict(file=path.name,size=len(buf),port=port,ms=int(ms),
                    transfer=round((end-first)*1000),total=round((end-start)*1000),
                    temp=float(temp.group(1)) if temp else None)

if __name__=='__main__':
    print(capture())

