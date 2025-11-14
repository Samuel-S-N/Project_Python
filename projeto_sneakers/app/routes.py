from typing import List
import json
import os
import uuid
from pathlib import Path
from werkzeug.utils import secure_filename

from flask import Blueprint, flash, redirect, render_template, request, url_for, jsonify, current_app
from flask_login import current_user, login_user, logout_user, login_required

from . import bcrypt, db, csrf
from .forms import LoginForm, RegistrationForm, SneakerForm
from .models import Sneaker, User

bp = Blueprint("routes", __name__)


def is_admin() -> bool:
    """Verifica se o usuário atual é admin."""
    return current_user.is_authenticated and current_user.email == "admin@snare.com"


def load_sneakers_from_json(json_path: str = None) -> List[dict]:
    """Carrega dados de sneakers de um arquivo JSON.
    
    Args:
        json_path: Caminho para o arquivo JSON. Se None, usa caminho padrão.
        
    Returns:
        Lista de dicionários com dados dos sneakers
    """
    if json_path is None:
        # Caminho padrão: resources/sneakers.json (relativo ao projeto)
        base_dir = Path(current_app.root_path).parent.parent
        json_path = base_dir / "resources" / "sneakers.json"
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        current_app.logger.error(f"Arquivo JSON não encontrado: {json_path}")
        return []
    except json.JSONDecodeError as e:
        current_app.logger.error(f"Erro ao decodificar JSON: {e}")
        return []


def import_sneakers_from_json(json_path: str = None) -> int:
    """Importa sneakers do arquivo JSON para o banco de dados.
    
    Args:
        json_path: Caminho para o arquivo JSON. Se None, usa caminho padrão.
        
    Returns:
        Número de sneakers importados
    """
    # Carrega dados do JSON
    sneakers_data = load_sneakers_from_json(json_path)
    
    if not sneakers_data:
        current_app.logger.warning("Nenhum dado de sneaker encontrado no JSON")
        return 0
    
    imported_count = 0
    
    for sneaker_data in sneakers_data:
        try:
            # Verifica se o sneaker já existe (por nome+marca+cw)
            existing = Sneaker.query.filter_by(
                name=sneaker_data.get('modelo'),
                brand=sneaker_data.get('marca'),
                colorway=sneaker_data.get('cw')
            ).first()
            
            if existing:
                sneaker = existing
            else:
                sneaker = Sneaker()
            
            # Preenche campos básicos (sempre atualiza, mesmo se existir)
            sneaker.name = sneaker_data.get('modelo', '')
            sneaker.brand = sneaker_data.get('marca', '')
            sneaker.type = sneaker_data.get('estilo', '').lower()
            sneaker.colorway = sneaker_data.get('cw', '')
            sneaker.description = sneaker_data.get('descricao', '') or 'Sem descrição'
            
            # Define cores (array) - sempre atualiza
            cores = sneaker_data.get('cores', [])
            if cores:
                sneaker.set_colors(cores)
            else:
                # Fallback: tenta parsear a string cor
                cor_str = sneaker_data.get('cor', '')
                if cor_str:
                    cores_list = [c.strip() for c in cor_str.replace(',', '/').split('/') if c.strip()]
                    sneaker.set_colors(cores_list)
            
            # Define imagens (array) - sempre atualiza
            imagens = sneaker_data.get('imagens', [])
            image_filenames = []
            
            if imagens:
                # Extrai apenas os filenames e normaliza
                for img in imagens:
                    if isinstance(img, dict):
                        filename = img.get('filename', '')
                    else:
                        filename = str(img)
                    
                    if filename:
                        image_filenames.append(filename)
            
            # Sempre atualiza as imagens, mesmo se vazio
            sneaker.set_images(image_filenames)
            
            # Salva no banco
            if not existing:
                db.session.add(sneaker)
            # Se já existe, os campos já foram atualizados acima
            # O SQLAlchemy detecta automaticamente as mudanças
            
            imported_count += 1
            
        except Exception as e:
            current_app.logger.error(f"Erro ao importar sneaker {sneaker_data.get('id')}: {e}")
            continue
    
    # Commit todas as alterações
    try:
        db.session.commit()
        current_app.logger.info(f"Importados {imported_count} sneakers do JSON")
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Erro ao commitar importação: {e}")
        raise
    
    return imported_count


def _seed_sneakers_if_empty() -> None:
    """Seeds sneakers do JSON se o banco estiver vazio."""
    try:
        sneaker_count = Sneaker.query.count()
    except Exception as e:
        # Se houver erro ao acessar o banco, apenas registra o erro
        # NÃO tenta recriar o banco automaticamente
        current_app.logger.error(f"Erro ao acessar banco de dados: {e}")
        current_app.logger.error("Se o banco estiver incompleto, execute: python3 fix_database.py")
        return
    
    if sneaker_count == 0:
        try:
            imported = import_sneakers_from_json()
            if imported > 0:
                current_app.logger.info(f"Seeds criados: {imported} sneakers importados do JSON")
            else:
                # Fallback para dados antigos se JSON não for encontrado
                current_app.logger.warning("JSON não encontrado, usando dados mockados como fallback")
                seed_data: List[Sneaker] = [
                    Sneaker(
                        name="Air SNARE One",
                        brand="SNARE",
                        type="lifestyle",
                        description="O clássico da plataforma SNARE. Conforto e estilo urbano.",
                    ),
                ]
                seed_data[0].set_images(["snares_air_one.png"])
                db.session.bulk_save_objects(seed_data)
                db.session.commit()
        except Exception as e:
            current_app.logger.error(f"Erro ao importar sneakers do JSON: {e}")
            # Fallback para dados antigos
            seed_data: List[Sneaker] = [
                Sneaker(
                    name="Air SNARE One",
                    brand="SNARE",
                    type="lifestyle",
                    description="O clássico da plataforma SNARE. Conforto e estilo urbano.",
                ),
            ]
            seed_data[0].set_images(["snares_air_one.png"])
            db.session.bulk_save_objects(seed_data)
            db.session.commit()


def _seed_test_user_if_not_exists() -> None:
    test_email = "admin@snare.com"
    user = User.query.filter_by(email=test_email).first()
    if not user:
        hashed_password = bcrypt.generate_password_hash("admin").decode("utf-8")
        test_user = User(email=test_email, password_hash=hashed_password)
        db.session.add(test_user)
        db.session.commit()


@bp.route("/")
def landing():
    """Landing page pública da plataforma SNARE."""
    return render_template("landing.html")


@bp.route("/catalogo")
@login_required
def catalogo():
    _seed_sneakers_if_empty()
    _seed_test_user_if_not_exists()
    sneakers = Sneaker.query.all()
    return render_template("catalogo.html", sneakers=sneakers)


@bp.route("/register", methods=["GET", "POST"])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode("utf-8")
        user = User(email=form.email.data.lower(), password_hash=hashed_password)
        db.session.add(user)
        db.session.commit()
        flash("Conta criada com sucesso!", "success")
        return redirect(url_for("routes.login"), code=303)
    return render_template("register.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        if user and bcrypt.check_password_hash(user.password_hash, form.password.data):
            login_user(user, remember=form.remember.data)
            flash("Login realizado com sucesso!", "success")
            return redirect(url_for("routes.catalogo"), code=303)
        else:
            flash("Email ou senha incorretos.", "error")
    return render_template("login.html", form=form)


@bp.route("/logout")
def logout():
    logout_user()
    flash("Você saiu da conta SNARE.", "info")
    return redirect(url_for("routes.login"), code=303)


@bp.route("/sneaker/<int:sneaker_id>")
@login_required
def sneaker_detail(sneaker_id: int):
    sneaker = Sneaker.query.get_or_404(sneaker_id)
    return render_template("detalhe_sneaker.html", sneaker=sneaker)


@bp.route("/favorites")
def favorites():
    # Temporariamente desabilitado - requer login
    if not current_user.is_authenticated:
        return render_template("favoritos.html", sneakers=[])
    favorite_sneakers = current_user.favorite_sneakers.all()
    return render_template("favoritos.html", sneakers=favorite_sneakers)


@bp.route("/add_favorite/<int:sneaker_id>", methods=["POST"])
def add_favorite(sneaker_id: int):
    # Temporariamente desabilitado - requer login
    if not current_user.is_authenticated:
        return redirect(request.referrer or url_for("routes.catalogo"), code=303)
    sneaker = Sneaker.query.get_or_404(sneaker_id)
    if sneaker not in current_user.favorite_sneakers:
        current_user.favorite_sneakers.append(sneaker)
        db.session.commit()
        flash(f"{sneaker.name} foi adicionado aos favoritos.", "success")
    return redirect(request.referrer or url_for("routes.catalogo"), code=303)


@bp.route("/remove_favorite/<int:sneaker_id>", methods=["POST"])
def remove_favorite(sneaker_id: int):
    # Temporariamente desabilitado - requer login
    if not current_user.is_authenticated:
        return redirect(request.referrer or url_for("routes.catalogo"), code=303)
    sneaker = Sneaker.query.get_or_404(sneaker_id)
    if sneaker in current_user.favorite_sneakers:
        current_user.favorite_sneakers.remove(sneaker)
        db.session.commit()
        flash(f"{sneaker.name} foi removido dos favoritos.", "info")
    return redirect(request.referrer or url_for("routes.favorites"), code=303)


def _sneaker_to_dict(sneaker: Sneaker) -> dict:
    """Converte um objeto Sneaker para dicionário JSON padronizado."""
    # Obtém lista de imagens
    image_list = sneaker.get_images()
    
    # Cria array de objetos de imagem
    imagens = []
    for idx, img_filename in enumerate(image_list, 1):
        imagens.append({
            "filename": img_filename,
            "url": url_for('static', filename=f'images/sneakers/{img_filename}'),
            "alt": f"{sneaker.brand} {sneaker.name} - {sneaker.colorway or ''} - Vista {idx}".strip()
        })
    
    # Imagem principal (primeira da lista, ou placeholder)
    imagem_principal = imagens[0] if imagens else {
        "filename": "placeholder.svg",
        "url": url_for('static', filename='images/placeholder.svg'),
        "alt": f"{sneaker.brand} {sneaker.name}"
    }
    
    # Primeira imagem para compatibilidade com código existente
    image_url = imagem_principal["url"]
    image_filename = imagem_principal["filename"]
    
    return {
        "id": sneaker.id,
        "modelo": sneaker.name,
        "name": sneaker.name,  # Mantém para compatibilidade
        "marca": sneaker.brand,
        "brand": sneaker.brand,  # Mantém para compatibilidade
        "estilo": sneaker.type,
        "type": sneaker.type,  # Mantém para compatibilidade
        "cw": sneaker.colorway or "",
        "cor": sneaker.color or "Não especificada",
        "cores": sneaker.get_colors(),
        "descricao": sneaker.description,
        "description": sneaker.description,  # Mantém para compatibilidade
        "imagens": imagens,
        "imagem_principal": imagem_principal,
        "image_filename": image_filename,  # Mantém para compatibilidade
        "image_url": image_url,  # Mantém para compatibilidade
        "urls": {
            "detalhes": url_for('routes.sneaker_detail', sneaker_id=sneaker.id),
            "adicionar_favorito": url_for('routes.add_favorite', sneaker_id=sneaker.id),
            "remover_favorito": url_for('routes.remove_favorite', sneaker_id=sneaker.id)
        }
    }


@bp.route("/api/sneakers")
@login_required
def api_sneakers():
    """Endpoint API que retorna todos os sneakers em JSON."""
    sneakers = Sneaker.query.all()
    return jsonify([_sneaker_to_dict(s) for s in sneakers])


@bp.route("/api/favorites")
def api_favorites():
    """Endpoint API que retorna os favoritos do usuário em JSON."""
    if not current_user.is_authenticated:
        return jsonify([])
    favorite_sneakers = current_user.favorite_sneakers.all()
    return jsonify([_sneaker_to_dict(s) for s in favorite_sneakers])


@bp.route("/postar-sneaker", methods=["GET", "POST"])
@login_required
def postar_sneaker():
    """Rota para usuários postarem novos sneakers."""
    form = SneakerForm()
    
    if form.validate_on_submit():
        try:
            # Processa upload de imagens
            images_dir = Path(current_app.root_path) / "static" / "images" / "sneakers"
            images_dir.mkdir(parents=True, exist_ok=True)
            
            uploaded_filenames = []
            allowed_extensions = {'jpg', 'jpeg', 'png', 'webp'}
            
            # Flask-WTF FileField com multiple=True não retorna lista diretamente
            # Precisamos usar request.files.getlist() para obter múltiplos arquivos
            files = request.files.getlist('images')
            
            # Remove arquivos vazios ou sem filename
            files = [f for f in files if f and f.filename]
            
            if not files:
                flash("Pelo menos uma imagem é obrigatória.", "error")
                return render_template("postar_sneaker.html", form=form)
            
            # Log para debug
            current_app.logger.info(f"Processando {len(files)} arquivo(s) de imagem")
            
            # Processa cada arquivo
            for file in files:
                if file and file.filename:
                    # Valida extensão
                    filename = secure_filename(file.filename)
                    file_ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
                    
                    if file_ext not in allowed_extensions:
                        flash(f"Extensão não permitida para {filename}. Use jpg, jpeg, png ou webp.", "error")
                        return render_template("postar_sneaker.html", form=form)
                    
                    # Gera nome único para evitar conflitos
                    unique_id = str(uuid.uuid4())[:8]
                    base_name = filename.rsplit('.', 1)[0]
                    new_filename = f"{secure_filename(base_name)}_{unique_id}.{file_ext}"
                    file_path = images_dir / new_filename
                    
                    # Salva arquivo
                    file.save(str(file_path))
                    uploaded_filenames.append(new_filename)
            
            if not uploaded_filenames:
                flash("Erro ao fazer upload das imagens.", "error")
                return render_template("postar_sneaker.html", form=form)
            
            # Cria objeto Sneaker
            sneaker = Sneaker(
                name=form.name.data.strip(),
                brand=form.brand.data.strip(),
                type=form.type.data.strip().lower(),
                colorway=form.colorway.data.strip(),
                description=form.description.data.strip()
            )
            
            # Processa cores (separadas por vírgula)
            colors_str = form.colors.data.strip()
            colors_list = [c.strip() for c in colors_str.split(',') if c.strip()]
            sneaker.set_colors(colors_list)
            
            # Define imagens
            sneaker.set_images(uploaded_filenames)
            
            # Log para debug - verifica se imagens foram salvas corretamente
            current_app.logger.info(f"Salvando sneaker com {len(uploaded_filenames)} imagem(ns): {uploaded_filenames}")
            current_app.logger.info(f"JSON salvo no banco: {sneaker.image_filenames}")
            
            # Verifica se get_images() retorna corretamente antes de salvar
            test_images = sneaker.get_images()
            current_app.logger.info(f"Teste get_images() retorna: {test_images} (tipo: {type(test_images)})")
            
            # Salva no banco
            db.session.add(sneaker)
            db.session.commit()
            
            # Verifica após commit
            db.session.refresh(sneaker)
            final_images = sneaker.get_images()
            current_app.logger.info(f"Após commit, get_images() retorna: {final_images}")
            
            flash(f"Sneaker '{sneaker.name}' postado com sucesso!", "success")
            return redirect(url_for("routes.catalogo"), code=303)
            
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Erro ao postar sneaker: {e}")
            flash("Erro ao postar sneaker. Tente novamente.", "error")
            return render_template("postar_sneaker.html", form=form)
    
    return render_template("postar_sneaker.html", form=form)


@bp.route("/delete-sneaker/<int:sneaker_id>", methods=["POST", "DELETE"])
@login_required
def delete_sneaker(sneaker_id: int):
    """Rota para admin deletar sneakers."""
    current_app.logger.info(f"Tentativa de deletar sneaker {sneaker_id} por usuário {current_user.email if current_user.is_authenticated else 'não autenticado'}")
    current_app.logger.info(f"Request method: {request.method}, Form data: {request.form}")
    
    if not is_admin():
        current_app.logger.warning(f"Acesso negado: usuário {current_user.email if current_user.is_authenticated else 'não autenticado'} tentou deletar sneaker")
        flash("Acesso negado. Apenas administradores podem deletar sneakers.", "error")
        return redirect(url_for("routes.catalogo"), code=303)
    
    sneaker = Sneaker.query.get_or_404(sneaker_id)
    current_app.logger.info(f"Deletando sneaker: {sneaker.name} (ID: {sneaker_id})")
    
    try:
        # Remove o sneaker dos favoritos de todos os usuários (cascade)
        # Como fans é um relacionamento lazy="dynamic", iteramos sobre os usuários
        for user in sneaker.fans:
            user.favorite_sneakers.remove(sneaker)
        
        # Deleta o sneaker
        sneaker_name = sneaker.name
        db.session.delete(sneaker)
        db.session.commit()
        
        current_app.logger.info(f"Sneaker '{sneaker_name}' deletado com sucesso")
        flash(f"Sneaker '{sneaker_name}' deletado com sucesso!", "success")
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Erro ao deletar sneaker {sneaker_id}: {e}", exc_info=True)
        flash("Erro ao deletar sneaker. Tente novamente.", "error")
    
    return redirect(url_for("routes.catalogo"), code=303)

