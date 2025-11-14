#!/usr/bin/env python3
"""Script para verificar e corrigir o banco de dados uma única vez."""

import os
import sys
from pathlib import Path

# Adiciona o diretório do projeto ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_and_fix_database():
    """Verifica o banco de dados e o corrige se necessário."""
    from app import create_app, db
    from app.models import Sneaker, User
    from sqlalchemy import inspect
    
    app = create_app()
    
    with app.app_context():
        print("=" * 70)
        print("VERIFICAÇÃO E CORREÇÃO DO BANCO DE DADOS")
        print("=" * 70)
        
        # Verifica o banco atual
        inspector = inspect(db.engine)
        
        # Lista de colunas esperadas no modelo Sneaker
        expected_columns = {
            'id', 'name', 'brand', 'type', 'colorway', 
            'color', 'colors', 'description', 'image_filenames'
        }
        
        print("\n📊 Verificando schema do banco de dados...")
        
        if 'sneaker' not in inspector.get_table_names():
            print("❌ Tabela 'sneaker' não existe")
            print("🔨 Criando tabelas...")
            db.create_all()
            print("✅ Tabelas criadas")
        else:
            columns = {col['name'] for col in inspector.get_columns('sneaker')}
            missing_columns = expected_columns - columns
            extra_columns = columns - expected_columns
            
            print(f"\n📋 Colunas encontradas: {len(columns)}")
            print(f"   {sorted(columns)}")
            
            if missing_columns:
                print(f"\n❌ Colunas faltando: {missing_columns}")
                print("🔨 Recriando banco de dados com schema completo...")
                
                # Backup do caminho do banco
                db_uri = app.config['SQLALCHEMY_DATABASE_URI']
                db_path = Path(db_uri.replace('sqlite:///', ''))
                
                if db_path.exists():
                    backup_path = db_path.parent / f"{db_path.stem}_backup.db"
                    print(f"💾 Fazendo backup: {backup_path}")
                    import shutil
                    shutil.copy2(db_path, backup_path)
                
                # Recria o banco
                db.drop_all()
                db.create_all()
                print("✅ Banco de dados recriado com schema completo")
            else:
                print("\n✅ Schema do banco está completo e correto!")
                if extra_columns:
                    print(f"   (Colunas extras encontradas: {extra_columns})")
        
        # Verifica novamente após correção
        print("\n🔍 Verificação final...")
        inspector = inspect(db.engine)
        if 'sneaker' in inspector.get_table_names():
            columns = {col['name'] for col in inspector.get_columns('sneaker')}
            missing = expected_columns - columns
            if not missing:
                print("✅ Banco de dados está completo e estável!")
                print("\n📝 O banco não será mais recriado automaticamente.")
                print("   Se precisar recriar no futuro, execute este script novamente.")
            else:
                print(f"❌ Ainda faltam colunas: {missing}")
        else:
            print("❌ Erro: Tabela não foi criada corretamente")
        
        print("\n" + "=" * 70)

if __name__ == "__main__":
    check_and_fix_database()

