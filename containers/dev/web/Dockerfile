FROM node:26-alpine

VOLUME /app

WORKDIR /app

COPY web/package.json .

COPY web/package-lock.json .

RUN npm install

# @todo Remove this! Workaround for https://github.com/npm/cli/issues/4828
# short version - package-lock deps with architecture specific bits break in containers 
RUN rm package-lock.json && rm -rf node_modules && npm i



CMD [ "npx",  "vite" ]