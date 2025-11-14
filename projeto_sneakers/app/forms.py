from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import BooleanField, PasswordField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError

from .models import User


class RegistrationForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField(
        "Senha",
        validators=[DataRequired(), Length(min=6, message="Use ao menos 6 caracteres.")],
    )
    confirm_password = PasswordField(
        "Confirmar Senha",
        validators=[DataRequired(), EqualTo("password", message="As senhas devem coincidir.")],
    )
    submit = SubmitField("Criar conta")

    def validate_email(self, field: StringField) -> None:
        user = User.query.filter_by(email=field.data.lower()).first()
        if user:
            raise ValidationError("Este email já está cadastrado.")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Senha", validators=[DataRequired()])
    remember = BooleanField("Lembrar-me")
    submit = SubmitField("Entrar")


class SneakerForm(FlaskForm):
    name = StringField("Modelo", validators=[DataRequired(message="O modelo é obrigatório.")])
    brand = StringField("Marca", validators=[DataRequired(message="A marca é obrigatória.")])
    type = StringField("Estilo", validators=[DataRequired(message="O estilo é obrigatório.")])
    colorway = StringField("Colorway (CW)", validators=[DataRequired(message="O colorway é obrigatório.")])
    colors = StringField("Cores", validators=[DataRequired(message="As cores são obrigatórias.")], 
                        render_kw={"placeholder": "Ex: Branco, Vermelho, Preto"})
    description = TextAreaField("Descrição", validators=[DataRequired(message="A descrição é obrigatória.")])
    images = FileField("Imagens", 
                      validators=[
                          FileAllowed(['jpg', 'jpeg', 'png', 'webp'], 
                                    message="Apenas arquivos de imagem são permitidos (jpg, jpeg, png, webp).")
                      ],
                      render_kw={"multiple": True})
    submit = SubmitField("Postar Sneaker")
    
    def validate_images(self, field):
        """Valida que pelo menos uma imagem foi enviada e tamanho máximo (5MB)."""
        if not field.data:
            raise ValidationError("Pelo menos uma imagem é obrigatória.")
        
        max_size = 5 * 1024 * 1024  # 5MB em bytes
        files = field.data if isinstance(field.data, list) else [field.data]
        
        # Remove None values
        files = [f for f in files if f]
        
        if not files:
            raise ValidationError("Pelo menos uma imagem é obrigatória.")
        
        for file in files:
            if file:
                file.seek(0, 2)  # Move para o final do arquivo
                size = file.tell()
                file.seek(0)  # Volta para o início
                if size > max_size:
                    raise ValidationError(f"O arquivo {file.filename} excede o tamanho máximo de 5MB.")
                if size == 0:
                    raise ValidationError(f"O arquivo {file.filename} está vazio.")

