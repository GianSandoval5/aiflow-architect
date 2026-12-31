FROM node:22-alpine
RUN apk upgrade --no-cache
WORKDIR /app
COPY package.json ./
RUN npm install
COPY . .
ENV API_URL=http://api:8000
RUN npm run build
USER node
EXPOSE 3000
CMD ["npm", "start"]
