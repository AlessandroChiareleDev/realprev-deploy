FROM mcr.microsoft.com/playwright:v1.40.0-jammy

WORKDIR /app

# Copiar arquivos do projeto
COPY package*.json ./
RUN npm install

COPY . .

# Comando para rodar os testes
CMD ["npx", "playwright", "test", "--headed"]
