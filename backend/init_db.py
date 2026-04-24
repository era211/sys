import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'test.db')

def get_db_connection():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def column_exists(cursor, table_name, column_name):
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    for col in columns:
        if col['name'] == column_name:
            return True
    return False

def table_exists(cursor, table_name):
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
    return cursor.fetchone() is not None

def init_database():
    print(f"数据库路径: {db_path}")
    print("开始初始化数据库...")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        print("\n1. 检查并创建 workstations 表...")
        if not table_exists(cursor, 'workstations'):
            cursor.execute("""
                CREATE TABLE workstations (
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
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP,
                    FOREIGN KEY (current_user_id) REFERENCES users (id)
                )
            """)
            print("   ✓ workstations 表创建成功")
        else:
            print("   - workstations 表已存在")
        
        print("\n2. 检查并添加 users 表的 bound_workstation_id 列...")
        if not column_exists(cursor, 'users', 'bound_workstation_id'):
            cursor.execute("ALTER TABLE users ADD COLUMN bound_workstation_id INTEGER")
            print("   ✓ bound_workstation_id 列添加成功")
        else:
            print("   - bound_workstation_id 列已存在")
        
        print("\n3. 检查并添加 attendances 表的 workstation_id 列...")
        if not column_exists(cursor, 'attendances', 'workstation_id'):
            cursor.execute("ALTER TABLE attendances ADD COLUMN workstation_id INTEGER")
            print("   ✓ workstation_id 列添加成功")
        else:
            print("   - workstation_id 列已存在")
        
        print("\n4. 创建 workstations 表的索引...")
        try:
            cursor.execute("CREATE INDEX IF NOT EXISTS ix_workstations_id ON workstations (id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS ix_workstations_code ON workstations (code)")
            print("   ✓ 索引创建成功")
        except Exception as e:
            print(f"   - 索引创建跳过: {e}")
        
        print("\n5. 检查是否需要初始化默认工位...")
        cursor.execute("SELECT COUNT(*) as count FROM workstations")
        count = cursor.fetchone()['count']
        
        if count == 0:
            print("   正在创建40个默认工位（8行5列）...")
            workstations = []
            rows = 8
            cols = 5
            
            for row in range(1, rows + 1):
                for col in range(1, cols + 1):
                    code = f"W{row:02d}-{col:02d}"
                    name = f"工位 {row}排{col}列"
                    workstations.append((code, name, row, col, 'available', 1))
            
            cursor.executemany("""
                INSERT INTO workstations (code, name, row, col, status, is_active)
                VALUES (?, ?, ?, ?, ?, ?)
            """, workstations)
            print(f"   ✓ 成功创建 {len(workstations)} 个默认工位")
        else:
            print(f"   - 已存在 {count} 个工位，无需初始化")
        
        conn.commit()
        print("\n" + "=" * 50)
        print("✅ 数据库初始化完成！")
        print("=" * 50)
        print("""
        已完成的变更：
        1. ✅ 创建 workstations 表（工位管理）
        2. ✅ users 表添加 bound_workstation_id 列（工位绑定）
        3. ✅ attendances 表添加 workstation_id 列（考勤关联工位）
        4. ✅ 创建必要的索引
        5. ✅ 初始化40个默认工位（8行5列布局）
        
        现在可以正常使用以下功能：
        - 签到签退（关联工位）
        - 工位绑定/解绑
        - 工位状态查看
        - 考勤统计
        """)
        
    except Exception as e:
        conn.rollback()
        print(f"\n❌ 初始化失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

def show_current_status():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    print("\n" + "=" * 50)
    print("当前数据库状态")
    print("=" * 50)
    
    tables = ['users', 'attendances', 'workstations']
    for table in tables:
        if table_exists(cursor, table):
            cursor.execute(f"SELECT COUNT(*) as count FROM {table}")
            count = cursor.fetchone()['count']
            
            cursor.execute(f"PRAGMA table_info({table})")
            columns = [col['name'] for col in cursor.fetchall()]
            
            print(f"\n{table} 表:")
            print(f"  - 记录数: {count}")
            print(f"  - 列: {', '.join(columns)}")
        else:
            print(f"\n{table} 表: 不存在")
    
    conn.close()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--status":
        show_current_status()
    else:
        init_database()
        show_current_status()
