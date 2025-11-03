FROM node:18-alpine

WORKDIR /app

# Copiar package files
COPY package*.json ./

# Instalar dependencias
RUN npm install

# Copiar código
COPY . .

# Exponer puerto
EXPOSE 3000

# Configurar para escuchar en todas las interfaces
ENV HOST=0.0.0.0

# Iniciar aplicación
CMD ["npm", "start"]

