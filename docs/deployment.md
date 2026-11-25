# Deploy Running Map on athlete.rghf.nl

Run each app as its own Compose project. The proxy is the only service publishing public ports. It reaches Running Map as `runningmap:8000` on the shared `app-ingress` Docker network. Keep databases and other internal services for future apps on their own project networks.

## Host setup

1. Use an SSH account with Docker access on the host. Check the installed Compose version and existing proxy before changing ports 80 and 443.
2. Point `runningmap.athlete.rghf.nl` at the public ingress and allow inbound TCP 80 and 443 for Caddy. Publish an IPv6 record only if the host can serve traffic over IPv6.
3. Run `docker network create app-ingress` once if that network does not exist. Set `INGRESS_NETWORK` for both projects if reusing a different network.

## Release Running Map

### GitHub Actions

The [CI and deploy workflow](../.github/workflows/runningmap.yml) builds the production image and runs Chromium regression tests on pull requests and pushes to `main`. The release job publishes the tested image to GHCR. The deploy job checks that the commit is still at the tip of `main`, then asks Athlete to pull the image by digest. Athlete updates only the Running Map container and restores the previous release if container health or public HTTPS verification fails.

Set up the restricted SSH deploy key once. Run these commands from a checkout using an existing administrator login to Athlete.

```sh
ssh-keygen -q -t ed25519 -N '' -C runningmap-github-actions -f ~/.ssh/runningmap-github-actions
ssh root@athlete.rghf.nl 'umask 022; cat > /usr/local/sbin/deploy-runningmap.new && install -o root -g root -m 0755 /usr/local/sbin/deploy-runningmap.new /usr/local/sbin/deploy-runningmap && rm /usr/local/sbin/deploy-runningmap.new' < deploy/athlete/deploy-runningmap.sh
printf 'restrict,command="/usr/local/sbin/deploy-runningmap" %s\n' "$(cat ~/.ssh/runningmap-github-actions.pub)" |
  ssh root@athlete.rghf.nl 'umask 077; mkdir -p ~/.ssh; cat >> ~/.ssh/authorized_keys'
```

In the GitHub repository settings, create a `production` environment restricted to the `main` branch. Add the contents of `~/.ssh/runningmap-github-actions` as the environment secret `ATHLETE_SSH_PRIVATE_KEY`. If the GHCR package already exists, grant this repository read and write access to it under the package's Actions access settings. The workflow uses its own short-lived GitHub token for registry access. After the workflow is on `main`, a push or manual run from `main` starts deployment.

Keep the SSH handler and Compose settings under administrator control on Athlete. The workflow uses the current release's Compose and provider settings and writes each deployed digest under `/srv/runningmap/releases`. To release changes to the shared proxy or provider gateway, update their Compose configuration on Athlete.

### Manual deployment

From a release checkout on the server, set the release image tag in the shell or a host-managed Compose environment file.

```sh
export RUNNINGMAP_IMAGE="runningmap:$(git rev-parse --short HEAD)"
```

The included gateway serves low-volume use with [public Nominatim](https://operations.osmfoundation.org/policies/nominatim/) and [FOSSGIS pedestrian routing](https://routing.openstreetmap.de/about.html). It limits each upstream to one request per second across visitors and caches geocoding responses. Keep a single gateway instance when using these public endpoints. For higher traffic, set `GEOCODING_BASE_URL` and `ROUTING_BASE_URL` to provisioned services. Geocoding must support the Nominatim `/search` API. Routing must support the OSRM Route API with a pedestrian graph. The routing URL includes the path immediately before the coordinates. Use public HTTPS URLs with CORS enabled or paths served by the same proxy. Keep provider credentials at the proxy or service.

```sh
docker compose -f compose.production.yml config --quiet
docker compose -f compose.production.yml pull runningmap-providers
docker compose -f compose.production.yml build
docker compose -f compose.production.yml up -d --no-build --pull never --wait
```

For an existing proxy, add the hostname there and connect the proxy to the ingress network. Route `/providers/*` to `runningmap-providers:8080` and other requests to `runningmap:8000`. For a new Caddy installation, put `deploy/caddy/` in a stable host directory shared by all releases and start it there. Keep its named volumes for certificate storage.

```sh
docker compose -f compose.yml run --rm --no-deps caddy caddy validate --config /etc/caddy/Caddyfile
docker compose -f compose.yml up -d
```

Add future apps by giving each project a unique service name on the ingress network and a hostname in the proxy config. After validating Caddy configuration changes, apply them with `docker compose -f compose.yml exec caddy caddy reload --config /etc/caddy/Caddyfile`.

## Verify and roll back

```sh
curl -fsS https://runningmap.athlete.rghf.nl/api/health
curl -fsS https://runningmap.athlete.rghf.nl/api/providers
```

Check that HTTP redirects to HTTPS and test the map, search, browser location, out-and-back routes, and loop routes from a browser. The health check covers the app process. The browser checks cover the external providers.

Keep the preceding image on the host. To roll back, set `RUNNINGMAP_IMAGE` to that release and rerun `up -d --no-build --pull never --wait`. Restore the previous provider settings as well if they changed with the release.

After a CI deployment, `/srv/runningmap/previous` points to the preceding release. To restore it manually, run the following on Athlete as administrator.

```sh
(
  set -e
  flock -w 120 9
  cd "$(readlink -f /srv/runningmap/previous)"
  docker compose -f compose.production.yml up -d --no-deps --no-build --pull never --wait runningmap
  curl -fsS https://runningmap.athlete.rghf.nl/api/health
  ln -sfn "$PWD" /srv/runningmap/current
) 9>/srv/runningmap/.deploy.lock
```
