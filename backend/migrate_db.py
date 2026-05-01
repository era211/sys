import sqlite3
from app.database import DATABASE_URL

def migrate_db():
    db_path = DATABASE_URL.replace('sqlite:///', '')
    
    print(f"数据库路径: {db_path}")
    print("开始数据库迁移...")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 1. 为 users 表添加 bound_workstation_id 列
        print("\n1. 为 users 表添加 bound_workstation_id 列...")
        try:
            cursor.execute("""
                ALTER TABLE users ADD COLUMN bound_workstation_id INTEGER
            """)
            print("   ✓ 成功添加 bound_workstation_id 列")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e):
                print("   - 列 bound_workstation_id 已存在")
            else:
                raise
        
        # 2. 为 users 表添加外键约束（如果需要）
        # 注意：SQLite 不支持在 ALTER TABLE 中添加外键约束，
        # 但我们可以在查询时忽略它，或者创建新表迁移数据
        
        # 3. 创建 workstations 表
        print("\n2. 创建 workstations 表...")
        try:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS workstations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code VARCHAR(50) NOT NULL UNIQUE,
                    name VARCHAR(100) NOT NULL,
                    location VARCHAR(200),
                    row INTEGER,
                    col INTEGER,
                    status VARCHAR(20) DEFAULT 'available',
                    description TEXT,
                    current_user_id INTEGER,
                    is_active BOOLEAN DEFAULT 1,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME,
                    FOREIGN KEY (current_user_id) REFERENCES users (id)
                )
            """)
            print("   ✓ workstations 表创建成功")
        except sqlite3.OperationalError as e:
            if "already exists" in str(e):
                print("   - workstations 表已存在")
            else:
                raise
        
        # 4. 为 workstations 表创建索引
        print("\n3. 为 workstations 表创建索引...")
        try:
            cursor.execute("CREATE INDEX IF NOT EXISTS ix_workstations_id ON workstations (id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS ix_workstations_code ON workstations (code)")
            print("   ✓ 索引创建成功")
        except Exception as e:
            print(f"   - 索引创建跳过: {e}")
        
        # 5. 为 attendances 表添加 workstation_id 列
        print("\n4. 为 attendances 表添加 workstation_id 列...")
        try:
            cursor.execute("""
                ALTER TABLE attendances ADD COLUMN workstation_id INTEGER
            """)
            print("   ✓ 成功添加 workstation_id 列")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e):
                print("   - 列 workstation_id 已存在")
            else:
                raise
        
        # 6. 检查并添加其他可能缺失的列
        # 这里我们不添加外键约束，因为 SQLite 不支持在 ALTER TABLE 中添加外键
        
        conn.commit()
        print("\n✅ 数据库迁移完成！")
        print("""
        已完成的变更：
        1. users 表添加 bound_workstation_id 列（用于工位绑定）
        2. 创建 workstations 表（工位管理）
        3. attendances 表添加 workstation_id 列（考勤关联工位）
        
        下一步操作：
        - 管理员登录后，进入"工位状态"页面
        - 点击"初始化工位"按钮创建40个默认工位
        """)
        
    except Exception as e:
        conn.rollback()
        print(f"\n❌ 迁移失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

def reset_database():
    """删除并重新创建数据库（仅用于测试环境）"""
    import os
    db_path = DATABASE_URL.replace('sqlite:///', '')
    
    print(f"⚠️  警告：此操作将删除现有数据库: {db_path}")
    print("⚠️  所有数据将被永久删除！")
    print("\n请确认：")
    print("  y - 确认删除并重建数据库")
    print("  其他键 - 取消操作")
    
    confirm = input("\n是否继续？(y/n): ").lower()
    
    if confirm == 'y':
        try:
            if os.path.exists(db_path):
                os.remove(db_path)
                print(f"\n✓ 已删除数据库: {db_path}")
            else:
                print(f"\n- 数据库不存在: {db_path}")
            
            print("\n现在创建新数据库...")
            from app.database import engine
            from app.models.models import Base
            Base.metadata.create_all(bind=engine)
            print("✓ 数据库表创建完成")
            
            print("\n✅ 数据库重置完成！")
            print("""
            下一步：
            1. 运行 python init_sample_data.py 初始化示例数据
            2. 启动后端和前端服务
            3. 使用以下账号登录：
               - 管理员：admin / admin123
               - 教师：teacher / teacher123
               - 学生：student / student123
            """)
            
        except Exception as e:
            print(f"\n❌ 重置失败: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("\n操作已取消")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--reset":
        reset_database()
    else:
        migrate_db()
