# Database Saver

定时备份远程数据库文件到本地的 Python 脚本。

## 使用方法

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置

编辑 `config.yaml` 文件：

```yaml
remote_host: example.com          # 远程服务器地址
remote_path: /path/to/database.db # 远程文件路径
local_backup_dir: ./back-up       # 本地备份目录
ssh_user: username                # SSH 用户名
ssh_port: 22                      # SSH 端口
ssh_key_path: ~/.ssh/id_rsa       # SSH 密钥路径
interval_hours: 1                 # 同步间隔（小时）
retention_hours: 24               # 备份保留时间（小时）
```

### 3. 运行

```bash
python sync.py
```

脚本会：
- 立即执行一次备份
- 每小时自动执行一次备份
- 备份文件命名格式：`database-20240101_1200.db`
- 自动清理超过 24 小时的旧备份
- 日志保存在 `./log/sync.log`

## 目录结构

```
.
├── config.yaml       # 配置文件
├── sync.py           # 主脚本
├── requirements.txt  # Python 依赖
├── log/              # 日志目录
└── back-up/          # 备份文件目录
```
