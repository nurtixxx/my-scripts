import os
import shutil
import argparse
import paramiko
from datetime import datetime

parser = argparse.ArgumentParser(description="Бэкап папки")
parser.add_argument("source", help="Что копируем")
parser.add_argument("dest", help="Куда копируем локально")
parser.add_argument("--remote-ip", help="IP удалённого сервера")
parser.add_argument("--remote-user", help="Пользователь на сервере")
parser.add_argument("--remote-path", help="Путь на сервере")
args = parser.parse_args()

# локальный бэкап
date = datetime.now().strftime("%Y-%m-%d_%H-%M")
backup_path = os.path.join(args.dest, date)
os.makedirs(args.dest, exist_ok=True)
shutil.copytree(args.source, backup_path)
print(f"Локальный бэкап создан: {backup_path}")

# отправка по SSH если указан remote-ip
if args.remote_ip:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(args.remote_ip, username=args.remote_user)
    sftp = ssh.open_sftp()
    
    for f in os.listdir(backup_path):
        local = os.path.join(backup_path, f)
        remote = os.path.join(args.remote_path, f)
        if os.path.isfile(local):
            sftp.put(local, remote)
            print(f"Отправлен: {f}")
    
    sftp.close()
    ssh.close()
    print("Готово.")
