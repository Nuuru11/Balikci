FROM node:22-bookworm-slim
WORKDIR /app
COPY balikci-v07.html /app/balikci-v07.html
COPY cloud/bot.cjs /app/cloud/bot.cjs
RUN node /app/cloud/bot.cjs --self-test
ENV BALIKCI_DATA=/data
CMD ["node", "/app/cloud/bot.cjs"]
