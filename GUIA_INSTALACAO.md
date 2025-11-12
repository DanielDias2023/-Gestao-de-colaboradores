# Guia de Instalação Rápida

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/phbodias/Gestao-de-colaboradores.git
   cd Gestao-de-colaboradores
   ```
2. **Crie e ative o ambiente virtual:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # Linux/Mac
   # ou
   .venv\Scripts\activate   # Windows
   ```
3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Execute as migrações e crie um superusuário:**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```
5. **Inicie o servidor:**
   ```bash
   python manage.py runserver
   ```
6. **Acesse:** [http://localhost:8000](http://localhost:8000)

Pronto! O sistema estará disponível para uso local.
