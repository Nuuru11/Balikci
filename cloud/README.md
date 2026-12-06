# Balıkcı Cloud (v0.7)

Official Lichess BOT accounts only. One instance per account. No personal-account automation.
The client accepts one casual standard blitz/rapid/classical challenge at a time, minimum 180 seconds base. It uses the trained v0.7 engine and a time-aware depth 6–10 target. No forced depth if clock is limited.

## Oracle Cloud Always Free VM (or a Linux VPS)
Create an Ubuntu VM with sufficient RAM and CPU using your own cloud account. Choose an Always Free eligible shape if available; confirm cost before provisioning. Free capacity and uptime are not guaranteed. Open the VM terminal through your provider or SSH. No inbound HTTP port is required.

Install Docker and Git on Ubuntu:
```sh
sudo apt-get update
sudo apt-get install -y docker.io git
sudo systemctl enable --now docker
git clone https://github.com/Nuuru11/Balikci.git
cd Balikci
```
Create a **private** token file OUTSIDE the repository. Use an existing official BOT account and a bot:play token. Never paste a token into chat, source code or a public site.
```sh
mkdir -p "$HOME/balikci-private"
chmod 700 "$HOME/balikci-private"
umask 077
read -rs -p 'Lichess BOT token: ' BOT_TOKEN; echo
printf 'LICHESS_TOKEN=%s\n' "$BOT_TOKEN" > "$HOME/balikci-private/bot.env"
unset BOT_TOKEN
```
Stop the Safari bot first. Run the offline test:
```sh
sudo docker run --rm -v "$PWD:/app:ro" node:22-bookworm-slim node /app/cloud/bot.cjs --self-test
```
Start the persistent worker:
```sh
sudo docker volume create balikci-data
sudo docker run -d --name balikci --restart unless-stopped \
  --env-file "$HOME/balikci-private/bot.env" \
  -v "$PWD:/app:ro" -v balikci-data:/data \
  node:22-bookworm-slim node /app/cloud/bot.cjs
sudo docker logs --tail 50 balikci
```
Verify "Connected BOT" in the logs, then send a single casual 15+10 challenge to the bot from a separate human account. Never connect the same bot in Safari and the cloud simultaneously.
Stop: `sudo docker stop balikci`. Resume: `sudo docker start balikci`. Follow logs: `sudo docker logs -f balikci`.
Learning and completed game records remain in the Docker volume (`learning.json`, `games.ndjson`). Back up the volume securely. Do not publish player records or secrets. This is a deployment package, not evidence that a cloud VM has been provisioned.

## Human move similarity (offline research only)
Use a held-out human-only PGN sample from https://database.lichess.org/ with comparable ratings and time controls. Exclude opening book moves, compare the exact human move with Balıkcı's predicted move, and report Top-1 agreement with sample size and time budget. The test is not a probability of being human or a fair-play evasion metric. Do not tune the live bot to evade detection. Keep BOT identity transparent.

A runnable offline benchmark is in human-similarity.py. It uses python-chess and Node, consumes a local uncompressed PGN (no automated bulk downloading), and reports top-1 agreement and sampling interval. Use a representative human-only source and never interpret it as a classification probability.
