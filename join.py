import getpass,time,serial
key=getpass.getpass("Wi-Fi key: ")
with serial.Serial("COM6",115200,timeout=0) as s:
    s.dtr=False
    s.rts=True
    time.sleep(.15)
    s.reset_input_buffer()
    s.rts=False
    end=time.monotonic()+24
    buf=bytearray()
    sent=False
    while time.monotonic()<end:
        time.sleep(.1)
        buf.extend(s.read(s.in_waiting))
        if b'READY' in buf and not sent:
            s.write(b'SET '+key.encode()+b'\n')
            sent=True
        if b'IP=' in buf or b'FAILED' in buf:
            break
    print(buf.replace(key.encode(),b'***').decode('ascii','backslashreplace')[-350:])
