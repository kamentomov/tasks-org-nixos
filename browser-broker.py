import socket, sys, subprocess, urllib.parse, os
opener, path = sys.argv[1:]
os.umask(0o077)
with socket.socket(socket.AF_UNIX) as server:
    server.bind(path)
    server.listen(4)
    while True:
        conn, _ = server.accept()
        with conn:
            conn.settimeout(2)
            try:
                data = conn.makefile('rb').readline(8193)
                url = data.decode('ascii').rstrip('\n')
                if len(data)>8192 or any(ord(c)<33 or ord(c)>126 for c in url): continue
                u = urllib.parse.urlsplit(url)
                if u.scheme != 'https' or u.netloc != 'github.com' or u.path != '/login/oauth/authorize': continue
                subprocess.Popen([opener, url], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except (OSError, ValueError, UnicodeError):
                continue
