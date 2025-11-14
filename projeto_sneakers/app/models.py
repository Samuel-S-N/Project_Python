from flask_login import UserMixin
from sqlalchemy import Text
import json

from . import db

favorites = db.Table(
    "favorites",
    db.Column("user_id", db.Integer, db.ForeignKey("user.id"), primary_key=True),
    db.Column("sneaker_id", db.Integer, db.ForeignKey("sneaker.id"), primary_key=True),
)


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)

    favorite_sneakers = db.relationship(
        "Sneaker",
        secondary=favorites,
        backref=db.backref("fans", lazy="dynamic"),
        lazy="dynamic",
    )

    def __repr__(self) -> str:
        return f"<User {self.email}>"


class Sneaker(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)  # Modelo
    brand = db.Column(db.String(80), nullable=False)  # Marca
    type = db.Column(db.String(80), nullable=False)   # Estilo
    colorway = db.Column(db.String(200), nullable=True)  # CW (Colorway)
    color = db.Column(db.String(120), nullable=True)  # Cor (string para display)
    colors = db.Column(Text, nullable=True)  # Array de cores em JSON para busca
    description = db.Column(db.Text, nullable=False)  # Descrição
    image_filenames = db.Column(Text, nullable=True)  # Array de imagens em JSON
    
    # Método para obter lista de imagens
    def get_images(self):
        """Retorna lista de nomes de arquivos de imagem."""
        if self.image_filenames:
            try:
                parsed = json.loads(self.image_filenames)
                # Garante que retorna uma lista
                if isinstance(parsed, list):
                    return parsed
                elif isinstance(parsed, str):
                    # Se for string, retorna como lista com um item
                    return [parsed] if parsed else []
                else:
                    # Outros tipos, converte para lista
                    return list(parsed) if parsed else []
            except (json.JSONDecodeError, TypeError) as e:
                # Se não for JSON válido, trata como string única (retrocompatibilidade)
                if isinstance(self.image_filenames, str):
                    return [self.image_filenames] if self.image_filenames else []
                return []
        return []
    
    # Método para definir lista de imagens
    def set_images(self, image_list):
        """Define a lista de nomes de arquivos de imagem.
        
        Args:
            image_list: Lista de strings com nomes de arquivos de imagem
        """
        if image_list:
            # Garante que é uma lista
            if not isinstance(image_list, list):
                image_list = [image_list] if image_list else []
            
            # Filtra valores vazios e None
            cleaned_list = [img for img in image_list if img and str(img).strip()]
            
            if cleaned_list:
                # Salva como JSON array
                self.image_filenames = json.dumps(cleaned_list)
            else:
                self.image_filenames = None
        else:
            self.image_filenames = None
    
    # Método para obter lista de cores
    def get_colors(self):
        """Retorna lista de cores individuais."""
        if self.colors:
            try:
                return json.loads(self.colors)
            except (json.JSONDecodeError, TypeError):
                # Se não for JSON válido, tenta parsear a string color
                if self.color:
                    return [c.strip() for c in self.color.replace(',', '/').split('/') if c.strip()]
                return []
        # Fallback: parsear a string color se colors não existir
        if self.color:
            return [c.strip() for c in self.color.replace(',', '/').split('/') if c.strip()]
        return []
    
    # Método para definir lista de cores
    def set_colors(self, color_list):
        """Define a lista de cores individuais.
        
        Args:
            color_list: Lista de strings com nomes das cores (ex: ["Branco", "Vermelho"])
        """
        if color_list:
            # Remove espaços e filtra vazios
            cleaned_colors = [c.strip() for c in color_list if c and c.strip()]
            if cleaned_colors:
                self.colors = json.dumps(cleaned_colors)
                # Atualiza também o campo color para display
                self.color = " / ".join(cleaned_colors)
            else:
                self.colors = None
                self.color = None
        else:
            self.colors = None
            self.color = None
    
    def has_color(self, color_name):
        """Verifica se o sneaker tem uma cor específica (case-insensitive)."""
        colors = self.get_colors()
        return any(c.lower() == color_name.lower() for c in colors)

    def __repr__(self) -> str:
        return f"<Sneaker {self.brand} {self.name}>"

