#!/usr/bin/env python3
"""Script para recriar o banco de dados com o schema completo e correto."""

import os
import sys
from pathlib import Path

# Adiciona o diretório do projeto ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Sneaker, User
from sqlalchemy import inspect

def check_database_schema():
    """Verifica se o schema do banco está completo."""
    app = create_app()
    
    with app.app_context():
        inspector = inspect(db.engine)
        
        # Lista de colunas esperadas no modelo Sneaker
        expected_columns = {
            'id', 'name', 'brand', 'type', 'colorway', 
            'color', 'colors', 'description', 'image_filenames'
        }
        
        if 'sneaker' not in inspector.get_table_names():
            print("❌ Tabela 'sneaker' não existe")
            return False
        
        columns = {col['name'] for col in inspector.get_columns('sneaker')}
        missing_columns = expected_columns - columns
        
        if missing_columns:
            print(f"❌ Colunas faltando: {missing_columns}")
            return False
        
        print(f"✅ Schema do banco está completo")
        print(f"   Colunas presentes: {sorted(columns)}")
        return True

def recreate_database():
    """Recria o banco de dados com o schema completo."""
    app = create_app()
    
    with app.app_context():
        print("=" * 60)
        print("RECRIAÇÃO DO BANCO DE DADOS")
        print("=" * 60)
        
        # Verifica se o banco existe
        db_path = Path(app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', ''))
        if db_path.exists():
            print(f"\n📁 Banco de dados encontrado: {db_path}")
            print(f"   Tamanho: {db_path.stat().st_size / 1024:.2f} KB")
            
            # Verifica o schema atual
            print("\n🔍 Verificando schema atual...")
            if check_database_schema():
                response = input("\n❓ O banco parece estar correto. Deseja recriá-lo mesmo assim? (s/N): ")
                if response.lower() != 's':
                    print("❌ Operação cancelada.")
                    return
            else:
                print("\n⚠️  Schema incompleto detectado. Recriando banco...")
        else:
            print(f"\n📁 Banco de dados não encontrado. Criando novo banco...")
        
        # Remove todas as tabelas
        print("\n🗑️  Removendo tabelas existentes...")
        try:
            db.drop_all()
            print("   ✓ Tabelas removidas")
        except Exception as e:
            print(f"   ⚠️  Aviso ao remover tabelas: {e}")
        
        # Cria todas as tabelas com o schema atualizado
        print("\n🔨 Criando tabelas com schema atualizado...")
        try:
            db.create_all()
            print("   ✓ Tabelas criadas")
        except Exception as e:
            print(f"   ❌ Erro ao criar tabelas: {e}")
            return
        
        # Verifica se o schema está correto agora
        print("\n✅ Verificando schema após criação...")
        if check_database_schema():
            print("\n" + "=" * 60)
            print("✅ BANCO DE DADOS RECRIADO COM SUCESSO!")
            print("=" * 60)
            print("\n📝 Próximos passos:")
            print("   1. Reinicie a aplicação Flask")
            print("   2. Os dados do JSON serão importados automaticamente")
            print("   3. O banco agora está estável e completo")
            print()
        else:
            print("\n❌ Erro: O schema ainda não está completo após a recriação.")
            print("   Verifique os modelos em app/models.py")

if __name__ == "__main__":
    recreate_database()
