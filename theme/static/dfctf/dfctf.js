/* Graphs, the Top players board and the event clock for the dfCTF theme.
   Names come from players, so they are only ever added as text, never as HTML. */
"use strict";

(() => {
  const init = window.init || {};
  const $ = id => document.getElementById(id);

  // Ten colors that stay apart from each other, for a dark and a light page.
  const COLORS = {
    dark: ["#0fbf5a", "#ffd23f", "#3f7ff0", "#f08a24", "#ff8fd0", "#22c3d6", "#9a63f5", "#e0353b", "#96613a", "#c9ccd1"],
    light: ["#0c9f4a", "#d9a400", "#1f55c8", "#ee7a14", "#ee5fb4", "#0fa9bd", "#7a3fe0", "#b81f25", "#74461f", "#6b6f76"],
  };
  const OWN_LINE = 1; // The yellow in COLORS, used on team and profile pages.

  const palette = () => COLORS[document.documentElement.dataset.bsTheme === "light" ? "light" : "dark"];
  const css = name => getComputedStyle(document.body).getPropertyValue(name).trim();
  const isSmall = () => window.innerWidth < 992;

  async function api(path) {
    const response = await fetch(`${init.urlRoot || ""}/api/v1${path}`, {
      headers: { "Content-Type": "application/json" },
      credentials: "same-origin",
    });
    if (!response.ok) throw new Error(`${path} answered ${response.status}`);
    return response.json();
  }

  function element(tag, options = {}, ...children) {
    const node = document.createElement(tag);
    Object.assign(node, options);
    node.append(...children);
    return node;
  }

  /* ---- Graphs ---------------------------------------------------------- */

  function running(entries) {
    let total = 0;
    return entries
      .map(entry => [new Date(entry.date).getTime(), entry.challenge ? entry.challenge.value : entry.value])
      .sort((a, b) => a[0] - b[0])
      .map(([time, value]) => [time, (total += value)]);
  }

  function tooltip(points) {
    const colors = palette();
    const when = new Date(points[0].value[0]).toLocaleString([], {
      month: "short", day: "numeric", hour: "2-digit", minute: "2-digit",
    });
    const box = element("div", {}, element("strong", { textContent: when }));
    for (const point of points) {
      const dot = element("i", { className: "df-dot" });
      dot.style.background = colors[point.data.slot];
      box.append(element("div", { className: "df-tip-row" }, dot,
        element("span", { textContent: point.seriesName }),
        element("strong", { textContent: point.value[1] })));
    }
    return box;
  }

  function graphOptions(lines, { legend, zoom }) {
    const colors = palette();
    const [text, muted, line, page, surface] =
      ["--df-text", "--df-muted", "--df-line", "--df-bg", "--df-surface"].map(css);
    const small = isSmall();
    return {
      animationDuration: 300,
      textStyle: { fontFamily: "Geist, system-ui, sans-serif" },
      tooltip: {
        trigger: "axis", confine: true, formatter: tooltip,
        backgroundColor: surface, borderColor: line,
        textStyle: { color: text }, axisPointer: { lineStyle: { color: muted } },
      },
      legend: {
        show: legend, type: small ? "scroll" : "plain", bottom: 0, itemGap: 18,
        textStyle: { color: text, fontSize: 14 }, inactiveColor: muted,
        pageTextStyle: { color: text }, pageIconColor: text, pageIconInactiveColor: muted,
        formatter: name => (name.length > 24 ? `${name.slice(0, 23)}…` : name),
      },
      grid: {
        left: 4, right: 20, top: zoom ? 52 : 16,
        bottom: legend ? (small ? 44 : 84) : 8, containLabel: true,
      },
      xAxis: {
        type: "time", splitNumber: small ? 3 : 6,
        axisLine: { lineStyle: { color: muted } },
        axisLabel: { color: muted, fontSize: 13, hideOverlap: true },
      },
      yAxis: {
        type: "value", minInterval: 1,
        axisLabel: { color: muted, fontSize: 13 },
        splitLine: { lineStyle: { color: line } },
      },
      dataZoom: zoom ? [{
        type: "slider", height: 20, top: 8,
        borderColor: line, backgroundColor: "transparent", fillerColor: "rgba(160, 157, 149, 0.14)",
        dataBackground: { lineStyle: { color: muted }, areaStyle: { color: muted, opacity: 0.15 } },
        selectedDataBackground: { lineStyle: { color: muted }, areaStyle: { color: muted, opacity: 0.2 } },
        handleStyle: { color: surface, borderColor: muted },
        moveHandleStyle: { color: muted, opacity: 0.5 },
        textStyle: { color: muted },
      }] : [],
      series: lines.map(({ id, name, slot, points, fill }) => ({
        id: String(id), name, type: "line", symbol: "circle", symbolSize: 8,
        lineStyle: { width: 2.5, color: colors[slot] },
        itemStyle: { color: page, borderColor: colors[slot], borderWidth: 2.5 },
        areaStyle: fill ? { color: colors[slot], opacity: 0.1 } : undefined,
        emphasis: { focus: "series", itemStyle: { color: colors[slot] } },
        blur: { lineStyle: { opacity: 0.15 }, itemStyle: { opacity: 0.15 } },
        data: points.map(value => ({ value, slot })),
      })),
    };
  }

  /* Draws into a box, and again whenever the size or light mode changes. */
  function graph(box, features) {
    let chart = null;
    let lines = [];
    const paint = () => {
      box.hidden = lines.length === 0;
      if (box.hidden) return;
      chart = chart || window.echarts.init(box);
      chart.resize();
      // Replacing only the lines keeps the player's zoom when scores refresh.
      chart.setOption(graphOptions(lines, features), { replaceMerge: ["series"] });
    };
    window.addEventListener("resize", paint);
    new MutationObserver(paint).observe(document.documentElement, {
      attributes: true, attributeFilter: ["data-bs-theme"],
    });
    return {
      draw(newLines) {
        lines = newLines;
        paint();
      },
      reset() {
        if (chart) chart.dispose();
        chart = null;
      },
    };
  }

  /* ---- Scoreboard ------------------------------------------------------ */

  // Each team prefers the color its number points to, so it keeps that color as
  // places change. If two want the same one, the newer team takes the next free.
  function colorSlots(ids) {
    const slots = new Map();
    const taken = new Set();
    for (const id of [...ids].sort((a, b) => a - b)) {
      let slot = id % 10;
      while (taken.has(slot)) slot = (slot + 1) % 10;
      taken.add(slot);
      slots.set(id, slot);
    }
    return slots;
  }

  function teamRows(standings, details) {
    return standings.map(team => ({
      id: team.account_id, name: team.name, url: team.account_url, score: team.score,
      bracket: team.bracket_id, note: team.bracket_name,
      isYou: team.account_id === (init.userMode === "teams" ? init.teamId : init.userId),
      entries: (details.get(team.account_id) || {}).solves || [],
    }));
  }

  function playerRows(standings, details) {
    const rows = standings.flatMap(team => (team.members || []).map(player => {
      const entries = ((details.get(team.account_id) || {}).solves || [])
        .filter(entry => entry.user_id === player.id);
      const scoring = entries.filter(entry => entry.value !== 0).map(entry => Date.parse(entry.date));
      return {
        id: player.id, name: player.name, url: `${init.urlRoot || ""}/users/${player.id}`,
        score: player.score, team: team.name, bracket: team.bracket_id,
        isYou: player.id === init.userId, entries,
        last: scoring.length ? Math.max(...scoring) : Infinity,
      };
    }));
    // Same rule as CTFd: on a tie, whoever got there first is ahead.
    return rows.filter(row => row.score > 0)
      .sort((a, b) => b.score - a.score || a.last - b.last || a.id - b.id);
  }

  function scoreboard(root) {
    const table = root.querySelector("table");
    const message = $("df-message");
    const chart = graph($("df-score-chart"), { legend: true, zoom: true });
    let view = "teams";
    let bracket = null;
    let standings = null;
    let details = new Map();

    function render() {
      const players = view === "players";
      const rows = (players ? playerRows : teamRows)(standings, details)
        .filter(row => bracket === null || row.bracket === bracket);
      const top = rows.slice(0, 10);
      const slots = colorSlots(top.map(row => row.id));

      table.hidden = rows.length === 0;
      message.hidden = rows.length > 0;
      message.textContent = "No scores yet";

      const heads = ["Place", players || init.userMode !== "teams" ? "Player" : "Team"];
      if (players) heads.push("Team");
      heads.push("Score");
      table.tHead.replaceChildren(element("tr", {}, ...heads.map((name, index) => element("th", {
        textContent: name, scope: "col",
        className: players && index === 2 ? "d-none d-md-table-cell" : "",
      }))));

      table.tBodies[0].replaceChildren(...rows.map((row, index) => {
        const name = element("td");
        const mark = element("i", { className: "df-line" });
        if (slots.has(row.id)) mark.style.setProperty("--slot", `var(--df-line-${slots.get(row.id)})`);
        name.append(mark, element("a", { href: row.url, textContent: row.name }));
        if (row.isYou) name.append(element("span", { className: "df-tag", textContent: "You" }));
        if (row.note) name.append(element("span", { className: "badge bg-secondary ms-2", textContent: row.note }));
        const cells = [element("th", { textContent: index + 1, scope: "row" }), name];
        if (players) cells.push(element("td", { textContent: row.team, className: "text-muted d-none d-md-table-cell" }));
        cells.push(element("td", { textContent: row.score }));
        return element("tr", {}, ...cells);
      }));

      chart.draw(top.filter(row => row.entries.length).map(row => ({
        id: row.id, name: row.name, slot: slots.get(row.id), points: running(row.entries),
      })));
    }

    async function refresh() {
      try {
        const [list, detail] = await Promise.all([api("/scoreboard"), api("/scoreboard/top/50")]);
        standings = list.data;
        details = new Map(Object.values(detail.data).map(team => [team.id, team]));
      } catch (error) {
        console.error(error);
        // Keep showing the last scores if a refresh fails.
        if (!standings) message.textContent = "Scores could not be loaded. Reload the page to try again.";
        return;
      }
      render();
    }

    const tabs = [...root.querySelectorAll("[role=tab]")];
    function choose(tab) {
      view = tab.dataset.view;
      for (const other of tabs) {
        other.setAttribute("aria-selected", other === tab);
        other.tabIndex = other === tab ? 0 : -1;
      }
      $("df-standings").setAttribute("aria-labelledby", tab.id);
      chart.reset();
      if (standings) render();
    }
    tabs.forEach((tab, index) => {
      tab.addEventListener("click", () => choose(tab));
      tab.addEventListener("keydown", event => {
        if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
        const next = tabs[(index + 1) % tabs.length];
        next.focus();
        choose(next);
      });
    });

    async function showBrackets() {
      const { data } = await api(`/brackets?type=${init.userMode}`);
      if (!data.length) return;
      const nav = $("df-brackets");
      const button = (id, name) => element("button", {
        type: "button", textContent: name, className: `nav-link${id === bracket ? " active" : ""}`,
        onclick: event => {
          bracket = id;
          nav.querySelectorAll("button").forEach(b => b.classList.toggle("active", b === event.target));
          chart.reset();
          if (standings) render();
        },
      });
      nav.append(button(null, "All"), ...data.map(item => button(item.id, item.name)));
      nav.hidden = false;
    }

    // Colors in the table come from CSS, so they follow light and dark mode.
    COLORS.dark.forEach((_, slot) => {
      const set = () => root.style.setProperty(`--df-line-${slot}`, palette()[slot]);
      set();
      new MutationObserver(set).observe(document.documentElement, {
        attributes: true, attributeFilter: ["data-bs-theme"],
      });
    });

    showBrackets().catch(console.error);
    refresh();
    setInterval(refresh, window.scoreboardUpdateInterval || 60000);
  }

  /* ---- Team and profile pages ------------------------------------------ */

  async function account(box) {
    const path = `/${box.dataset.kind}/${box.dataset.ident}`;
    const [solves, awards, fails] = await Promise.all(
      ["solves", "awards", "fails"].map(name => api(`${path}/${name}`)));

    const points = running([...solves.data, ...awards.data]);
    graph(box, { legend: false, zoom: false }).draw(points.length > 1 ? [{
      id: "score", name: "Score", slot: OWN_LINE, points, fill: true,
    }] : []);

    const tries = solves.meta.count + fails.meta.count;
    if (tries) {
      document.querySelector(".df-stats").append(element("div", {},
        element("dt", { textContent: "correct flags" }),
        element("dd", { textContent: `${Math.round((solves.meta.count / tries) * 100)}%` })));
    }

    const section = $("df-categories");
    if (!section) return;
    // Before the event starts CTFd does not list challenges, so totals are optional.
    const challenges = await api("/challenges").then(reply => reply.data, () => []);
    const count = (items, category) => items.filter(name => name === category).length;
    const solved = solves.data.map(solve => solve.challenge.category);
    const listed = challenges.map(challenge => challenge.category);
    for (const category of new Set([...listed, ...solved])) {
      const done = count(solved, category);
      const total = Math.max(count(listed, category), done);
      const bar = element("i");
      bar.style.width = `${(done / total) * 100}%`;
      section.append(element("div", { className: "df-category" },
        element("span", { textContent: category }),
        element("div", { className: "df-bar" }, bar),
        element("span", { textContent: listed.length ? `${done} of ${total}` : done })));
    }
    section.hidden = false;
  }

  /* ---- Event time on the home page ------------------------------------- */

  function clock(list) {
    const [start, end] = [list.dataset.start, list.dataset.end].map(value => Number(value) * 1000);
    const date = time => new Date(time).toLocaleString([], {
      weekday: "short", month: "short", day: "numeric", hour: "numeric", minute: "2-digit",
    });
    const length = ms => {
      const minutes = Math.ceil(ms / 60000);
      const [days, hours, rest] = [Math.floor(minutes / 1440), Math.floor((minutes % 1440) / 60), minutes % 60];
      return [[days, "d"], [hours, "hr"], [rest, "min"]]
        .filter(([amount]) => amount).slice(0, 2).map(([amount, unit]) => `${amount} ${unit}`).join(" ");
    };
    const update = () => {
      const now = Date.now();
      const rows = [];
      if (start) rows.push([now < start ? "Starts" : "Started", date(start)]);
      if (end) rows.push([now < end ? "Ends" : "Ended", date(end)]);
      if (start && now < start) rows.push(["Starts in", length(start - now)]);
      else if (end && now < end) rows.push(["Time left", length(end - now)]);
      list.replaceChildren(...rows.map(([name, value]) => element("div", {},
        element("dt", { textContent: name }), element("dd", { textContent: value }))));
      list.hidden = false;
    };
    update();
    setInterval(update, 10000);
  }

  if ($("df-scoreboard")) scoreboard($("df-scoreboard"));
  if ($("df-account-chart")) account($("df-account-chart")).catch(console.error);
  const when = document.querySelector(".df-when");
  if (when) clock(when);
})();
