FROM node:24-bookworm-slim
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
ENV NEXT_TELEMETRY_DISABLED=1
ENV API_ORIGIN=http://api:8000
RUN npm run build
USER node
CMD ["npm","start"]
