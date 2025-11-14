#!/usr/bin/env python3
"""Script para re-importar sneakers do JSON, atualizando todos os dados incluindo imagens."""

import os
import sys
from pathlib import Path

# Adiciona o diretório do projeto ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Sneaker
from app.routes import import_sneakers_from_json

def reimport_sneakers():
    """Re-importa todos os sneakers do JSON, atualizando os dados existentes."""
    app = create_app()
    
    with app.app_context():
        print("=" * 70)
        print("RE-IMPORTAÇÃO DE SNEAKERS DO JSON")
        print("=" * 70)
        
        # Conta sneakers antes da importação
        count_before = Sneaker.query.count()
        print(f"\n📊 Sneakers no banco antes: {count_before}")
        
        # Re-importa os dados do JSON
        print("\n🔄 Re-importando dados do JSON...")
        try:
            imported_count = import_sneakers_from_json()
            print(f"✅ Importados/atualizados: {imported_count} sneakers")
        except Exception as e:
            print(f"❌ Erro ao importar: {e}")
            return
        
        # Conta sneakers depois da importação
        count_after = Sneaker.query.count()
        print(f"📊 Sneakers no banco depois: {count_after}")
        
        # Verifica os sneakers que deveriam ter imagens
        print("\n🔍 Verificando imagens dos sneakers...")
        sneakers = Sneaker.query.all()
        for sneaker in sneakers:
            images = sneaker.get_images()
            if images:
                print(f"✅ {sneaker.brand} {sneaker.name} ({sneaker.colorway}): {len(images)} imagens")
            else:
                print(f"❌ {sneaker.brand} {sneaker.name} ({sneaker.colorway}): SEM IMAGENS")
        
        # Verifica especificamente os Jordan 4 e Jordan 1 High
        print("\n🔍 Verificando Air Jordan 4 e Air Jordan 1 High...")
        jordan4 = Sneaker.query.filter(Sneaker.name.like('%Jordan 4%')).all()
        jordan1 = Sneaker.query.filter(Sneaker.name.like('%Jordan 1 High%')).all()
        
        print(f"\nAir Jordan 4: {len(jordan4)} sneakers")
        for j4 in jordan4:
            images = j4.get_images()
            if images:
                print(f"  ✅ {j4.colorway}: {len(images)} imagens - {images[0]}")
            else:
                print(f"  ❌ {j4.colorway}: SEM IMAGENS")
        
        print(f"\nAir Jordan 1 High: {len(jordan1)} sneakers")
        for j1 in jordan1:
            images = j1.get_images()
            if images:
                print(f"  ✅ {j1.colorway}: {len(images)} imagens - {images[0]}")
            else:
                print(f"  ❌ {j1.colorway}: SEM IMAGENS")
        
        print("\n" + "=" * 70)
        print("✅ RE-IMPORTAÇÃO CONCLUÍDA!")
        print("=" * 70)

if __name__ == "__main__":
    reimport_sneakers()

