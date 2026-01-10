# ============================================================================
# Dockerfile - Frontend React
# ============================================================================

FROM node:20-alpine

# Metadados
LABEL maintainer="RealizandoPrev"
LABEL description="Frontend React para sistema S-2501"

# Diretório de trabalho
WORKDIR /app

# Variáveis de ambiente para desenvolvimento
ENV NODE_ENV=development
ENV CHOKIDAR_USEPOLLING=true
ENV WATCHPACK_POLLING=true

# Copiar package.json primeiro (para cache de layers)
COPY package*.json ./

# Instalar dependências
RUN npm install

# Copiar código da aplicação
COPY . .

# Expor porta
EXPOSE 3000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost:3000 || exit 1

# Comando de inicialização (desenvolvimento)
CMD ["npm", "start"]
