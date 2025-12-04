#!/usr/bin/env python3
import os
import yaml
import subprocess
import logging
from datetime import datetime, timedelta
from pathlib import Path
import schedule
import time
from logging.handlers import RotatingFileHandler

class RsyncBackup:
    def __init__(self, config_path='config.yaml'):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        self.validate_config()
        self.setup_logging()
        self.ensure_dirs()

    def validate_config(self):
        required_keys = ['remote_host', 'remote_path', 'local_backup_dir',
                        'ssh_user', 'ssh_port', 'ssh_key_path',
                        'interval_hours', 'retention_hours']
        for key in required_keys:
            if key not in self.config:
                raise ValueError(f"配置文件缺少必需字段: {key}")

    def setup_logging(self):
        log_dir = Path('./log')
        log_dir.mkdir(parents=True, exist_ok=True)

        handler = RotatingFileHandler(
            log_dir / 'sync.log',
            maxBytes=10*1024*1024,
            backupCount=5,
            encoding='utf-8'
        )
        handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        ))

        self.logger = logging.getLogger('RsyncBackup')
        self.logger.setLevel(logging.INFO)
        self.logger.addHandler(handler)
        self.logger.addHandler(logging.StreamHandler())

    def ensure_dirs(self):
        Path(self.config['local_backup_dir']).mkdir(parents=True, exist_ok=True)

    def sync(self):
        try:
            self.logger.info("开始同步...")

            remote_file = self.config['remote_path']
            filename = os.path.basename(remote_file)
            name, ext = os.path.splitext(filename)

            timestamp = datetime.now().strftime('%Y%m%d_%H%M')
            backup_filename = f"{name}-{timestamp}{ext}"
            backup_path = Path(self.config['local_backup_dir']) / backup_filename

            remote_src = f"{self.config['ssh_user']}@{self.config['remote_host']}:{remote_file}"

            scp_cmd = [
                'scp',
                '-i', self.config['ssh_key_path'],
                '-P', str(self.config['ssh_port']),
                remote_src,
                str(backup_path)
            ]
            print(scp_cmd)

            result = subprocess.run(
                scp_cmd,
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                self.logger.info(f"同步成功: {backup_filename}")
                self.cleanup_old_backups()
            else:
                self.logger.error(f"同步失败: {result.stderr}")

        except Exception as e:
            self.logger.error(f"同步出错: {str(e)}")

    def cleanup_old_backups(self):
        try:
            backup_dir = Path(self.config['local_backup_dir'])
            retention_hours = self.config['retention_hours']
            cutoff_time = datetime.now() - timedelta(hours=retention_hours)

            remote_file = self.config['remote_path']
            filename = os.path.basename(remote_file)
            name, ext = os.path.splitext(filename)

            for file in backup_dir.iterdir():
                if file.is_file() and file.stem.startswith(f"{name}-") and file.suffix == ext:
                    file_time = datetime.fromtimestamp(file.stat().st_mtime)
                    if file_time < cutoff_time:
                        file.unlink()
                        self.logger.info(f"删除旧备份: {file.name}")

        except Exception as e:
            self.logger.error(f"清理旧备份出错: {str(e)}")

    def run(self):
        self.logger.info("备份服务启动")

        schedule.every(self.config['interval_hours']).hours.do(self.sync)
        self.sync()

        while True:
            schedule.run_pending()
            time.sleep(60)

if __name__ == '__main__':
    backup = RsyncBackup()
    backup.run()
