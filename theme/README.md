# dfCTF theme

Only the pages dfCTF changes are here: home, scoreboard, team and profile. CTFd uses
its own theme for every page a theme leaves out, so the challenges page is CTFd's.
Colors and fonts are in [`branding/dfctf.css`](../branding/dfctf.css).

There is nothing to build. Restart CTFd after editing a template:
`docker compose restart ctfd`.

The templates are adapted from CTFd 3.8.9's `core` theme (Apache 2.0). When updating
CTFd, compare `teams/private.html` with the new version, because its pop-up forms are
copied from there.

`static/dfctf/echarts.common.min.js` is Apache ECharts 5.6.0, unmodified. Its license and
notice are in `licenses/`.
