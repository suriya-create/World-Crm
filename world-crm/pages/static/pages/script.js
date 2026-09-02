/* ==========================================================================
   CRM Dashboard — vanilla JS (no React)
   Exact colors sampled from the reference screenshot
========================================================================== */
const COLORS = {
  rail: "#0A0B0B",
  topnav: "#34495E",
  mainBg: "#EEF1F9",
  cardBorder: "#E3E7F3",
  sidebarBorder: "#DCDBEE",
  searchBorder: "#C0C8E2",
  placeholder: "#9FABC5",
  folderIcon: "#7D8AA7",
  upgrade: "#29B6F6",
  textPrimary: "#31394A",
  textSecondary: "#6B7A99",
};

/* --------------------------------------------------------------------
   Data
-------------------------------------------------------------------- */
const RAIL_ITEMS = [
  { icon: "home", label: "Home", dot: true },
  { icon: "users", label: "CRM" },
  { icon: "radio", label: "SalesIQ" },
  { icon: "inbox", label: "Desk" },
  { icon: "folder-kanban", label: "Projects" },
  { icon: "palette", label: "Brand Studio" },
  { icon: "megaphone", label: "Marketing" },
  { icon: "flag", label: "Campaigns" },
  { icon: "package", label: "Inventory" },
  { icon: "wallet", label: "Finance" },
  { icon: "bar-chart-2", label: "Reports" },
  { icon: "line-chart", label: "Analytics" },
  { icon: "settings", label: "Settings" },
];

const NAV_ITEMS = [
  { label: "Workqueue", sparkle: true, chevron: true, sub: ["My Open Tasks", "Overdue", "Completed"] },
  { label: "Sales", chevron: true, sub: ["Leads", "Deals", "Accounts", "Contacts"] },
  { label: "Activities", chevron: true, sub: ["Tasks", "Calls", "Meetings", "Events"] },
  { label: "Inventory", chevron: true, sub: ["Products", "Price Books", "Vendors"] },
  { label: "Support", chevron: true, sub: ["Tickets", "Solutions"] },
  { label: "Integrations", chevron: true, sub: ["Marketplace", "Webhooks"] },
  { label: "Projects", chevron: false },
  { label: "Services", chevron: false },
  { label: "Voice of the Customer", chevron: false },
];

const MODULES = ["CRM Teams", "Sales Team", "Support Team", "Marketing Team"];
const TOP_TABS = ["Home", "Modules", "Reports", "Analytics", "My Requests", "Agents"];

const STATS = [
  { label: "My Open Deals", value: 6 },
  { label: "My Untouched D...", value: 1 },
  { label: "My Calls Today", value: 0 },
  { label: "My Leads", value: 10 },
];

const TABLES = [
  { title: "Today's Leads", columns: ["Lead Name", "Company"], emptyText: "No Leads found." },
  { title: "My Deals Closing This Month", columns: ["Deal Name", "Amount"], emptyText: "No Deals found." },
];

const UNREAD_ITEMS = ["Priya Sharma: Can you review this deal?", "Support bot: New ticket #1042"];
const CHANNEL_ITEMS = ["#sales-team", "#general", "#support-escalations"];
const CONTACT_ITEMS = ["Priya Sharma", "Arun Kumar", "Zoho Support"];

/* --------------------------------------------------------------------
   App state
-------------------------------------------------------------------- */
const state = {
  activeRail: "Home",
  activeTopTab: "Home",
  secondaryCollapsed: false,
  activeStat: null,
  mobileDrawerOpen: false,
  navQuery: "",
  navExpanded: {},
  currentModule: "CRM Teams...",
  currentHome: "K Suriya's Home",
  unreadCount: 1,
  bottomPanel: null, // 'unread' | 'channels' | 'contacts' | null
  chatMessages: [],
  tableState: TABLES.map(() => ({
    sortDir: null,
    visibleCols: {},
  })),
};
TABLES.forEach((t, i) => t.columns.forEach((c) => (state.tableState[i].visibleCols[c] = true)));

/* --------------------------------------------------------------------
   Small helpers
-------------------------------------------------------------------- */
function el(html) {
  const div = document.createElement("div");
  div.innerHTML = html.trim();
  return div.firstElementChild;
}

function closeAllDropdowns() {
  document.querySelectorAll(".dropdown-menu").forEach((m) => m.classList.add("hidden"));
}

function refreshIcons() {
  if (window.lucide) window.lucide.createIcons();
}

/* --------------------------------------------------------------------
   Sidebar (icon rail) — renders into both the desktop slot and the
   mobile drawer slot, kept in sync via class name (not id).
-------------------------------------------------------------------- */
function railHTML() {
  const items = RAIL_ITEMS.map(({ icon, label, dot }) => {
    const active = state.activeRail === label;
    return `
      <button data-rail="${label}" class="rail-btn flex flex-col items-center gap-1 w-full py-2 relative rounded ${
        active ? "text-white" : "text-gray-400 hover:text-white"
      }">
        ${active ? '<span class="absolute left-0 top-1 bottom-1 w-[3px] bg-blue-500 rounded-r"></span>' : ""}
        <span class="relative">
          <i data-lucide="${icon}" class="w-5 h-5"></i>
          ${dot && active ? '<span class="absolute -top-0.5 -right-1 w-1.5 h-1.5 rounded-full bg-emerald-400"></span>' : ""}
        </span>
        <span class="text-[10px] leading-none tracking-wide">${label}</span>
      </button>`;
  }).join("");

  return `
  <div class="flex flex-col items-center w-[70px] shrink-0 text-white py-3 h-full" style="background-color:${COLORS.rail};">
    <button class="text-gray-300 hover:text-white mb-4 p-1.5 rounded hover:bg-white/10 shrink-0" title="Toggle menu">
      <i data-lucide="menu" class="w-5 h-5"></i>
    </button>
    <div class="flex flex-col items-center gap-1 w-full flex-1 min-h-0 overflow-y-auto" style="scrollbar-width:none;">
      ${items}
      <button class="flex flex-col items-center gap-1 w-full py-2 text-gray-400 hover:text-white">
        <i data-lucide="more-horizontal" class="w-5 h-5"></i>
        <span class="text-[10px] leading-none">•••</span>
      </button>
    </div>
    <div class="flex flex-col items-center gap-3 w-full pb-1 shrink-0">
      <div class="text-center leading-tight">
        <div class="text-[10px] text-gray-400">In Trial</div>
        <button class="text-[10px] font-medium hover:underline" style="color:${COLORS.upgrade};">UPGRADE</button>
      </div>
      <button class="flex flex-col items-center gap-1 w-full py-1.5 text-gray-400 hover:text-white">
        <i data-lucide="clock" class="w-5 h-5"></i>
        <span class="text-[10px] leading-none">Recent Items</span>
      </button>
      <button class="flex flex-col items-center gap-1 w-full py-1.5 text-gray-400 hover:text-white">
        <i data-lucide="star" class="w-5 h-5"></i>
        <span class="text-[10px] leading-none">Favorites</span>
      </button>
    </div>
  </div>`;
}

function renderRail() {
  document.getElementById("rail-slot").innerHTML = railHTML();
  document.getElementById("drawer-rail-slot").innerHTML = railHTML();
  refreshIcons();
}

/* --------------------------------------------------------------------
   Secondary sidebar (folder nav) — desktop + mobile drawer + collapsed
-------------------------------------------------------------------- */
function secondarySidebarExpandedHTML(mobile) {
  const filtered = NAV_ITEMS.filter((n) => n.label.toLowerCase().includes(state.navQuery.toLowerCase()));

  const navHTML = filtered.length
    ? filtered
        .map((item) => {
          const expanded = !!state.navExpanded[item.label];
          const subHTML =
            item.chevron && expanded
              ? `<div class="ml-8 mb-1">${item.sub
                  .map(
                    (s) =>
                      `<button class="w-full text-left px-2 py-1.5 text-[12.5px] text-gray-500 hover:text-blue-600 hover:bg-gray-50 rounded">${s}</button>`
                  )
                  .join("")}</div>`
              : "";
          return `
          <div>
            <button data-nav-toggle="${item.label}" class="w-full flex items-center gap-2.5 px-2.5 py-2 rounded-md text-[13px] text-gray-700 hover:bg-gray-100">
              <span class="relative shrink-0">
                <i data-lucide="folder" class="w-4 h-4" style="color:${COLORS.folderIcon};"></i>
                ${item.sparkle ? '<i data-lucide="sparkles" class="w-[9px] h-[9px] absolute -top-1 -right-1 text-amber-400"></i>' : ""}
              </span>
              <span class="flex-1 text-left truncate">${item.label}</span>
              ${
                item.chevron
                  ? `<i data-lucide="chevron-right" class="w-[14px] h-[14px] text-gray-300 shrink-0 transition-transform ${
                      expanded ? "rotate-90" : ""
                    }"></i>`
                  : ""
              }
            </button>
            ${subHTML}
          </div>`;
        })
        .join("")
    : `<div class="text-center text-[12px] text-gray-400 py-6">No modules found.</div>`;

  return `
  <div class="flex flex-col w-[220px] shrink-0 bg-white border-r relative h-full" style="border-color:${COLORS.sidebarBorder};">
    <div class="p-3 border-b" style="border-color:${COLORS.sidebarBorder};">
      <div class="relative">
        <button data-module-toggle class="w-full flex items-center gap-2 px-2.5 py-2 rounded-md border hover:bg-gray-50 text-left" style="border-color:${COLORS.sidebarBorder};">
          <span class="w-5 h-5 rounded text-white text-[9px] font-bold flex items-center justify-center shrink-0" style="background-color:#8B4513;">CT</span>
          <span class="text-[13px] text-gray-800 flex-1 truncate current-module-label">${state.currentModule}</span>
          <i data-lucide="chevron-down" class="w-[14px] h-[14px] text-gray-400 shrink-0"></i>
          <span data-more-toggle class="text-gray-400 shrink-0"><i data-lucide="more-horizontal" class="w-[14px] h-[14px]"></i></span>
        </button>
        <div data-module-menu class="dropdown-menu hidden absolute left-0 top-11 z-50 bg-white rounded-lg border shadow-lg py-1.5 w-full" style="border-color:${COLORS.cardBorder};">
          ${MODULES.map(
            (m) =>
              `<button class="menu-item module-option" data-module="${m}"><span class="flex-1 text-left">${m}</span>${
                state.currentModule.startsWith(m) ? '<i data-lucide="check" class="w-[14px] h-[14px] text-blue-500"></i>' : ""
              }</button>`
          ).join("")}
        </div>
        <div data-more-menu class="dropdown-menu hidden absolute right-0 top-11 z-50 bg-white rounded-lg border shadow-lg py-1.5 w-40" style="border-color:${COLORS.cardBorder};">
          <button class="menu-item"><i data-lucide="settings" class="w-[15px] h-[15px] text-gray-400"></i>Manage Modules</button>
          <button class="menu-item"><i data-lucide="plus" class="w-[15px] h-[15px] text-gray-400"></i>Add Module</button>
        </div>
      </div>
    </div>

    <div class="px-3 pt-3 pb-2">
      <div class="flex items-center gap-2 px-2.5 py-1.5 rounded-md border bg-gray-50" style="border-color:${COLORS.searchBorder};">
        <i data-lucide="search" class="w-[14px] h-[14px] text-gray-400"></i>
        <input type="text" data-nav-search value="${state.navQuery}" placeholder="Search" class="bg-transparent text-[13px] outline-none flex-1 text-gray-600 placeholder:text-gray-400" />
        ${state.navQuery ? '<button data-nav-clear><i data-lucide="x" class="w-[13px] h-[13px] text-gray-400"></i></button>' : ""}
      </div>
    </div>

    <nav class="flex-1 overflow-y-auto px-1.5 py-1">${navHTML}</nav>

    ${
      !mobile
        ? `<button data-collapse-sidebar class="absolute top-1/2 -right-3.5 -translate-y-1/2 w-7 h-7 rounded-full bg-blue-600 text-white flex items-center justify-center shadow-md hover:bg-blue-700" title="Collapse sidebar">
            <i data-lucide="chevron-left" class="w-[14px] h-[14px]"></i>
          </button>`
        : ""
    }
  </div>`;
}

function secondarySidebarCollapsedHTML() {
  return `
  <div class="flex flex-col items-center w-[52px] shrink-0 bg-white border-r relative h-full py-3 gap-3" style="border-color:${COLORS.sidebarBorder};">
    <button data-expand-sidebar class="w-7 h-7 rounded-full bg-blue-600 text-white flex items-center justify-center shadow-md hover:bg-blue-700 mb-2" title="Expand sidebar">
      <i data-lucide="chevron-right" class="w-[14px] h-[14px]"></i>
    </button>
    ${[0, 1, 2, 3]
      .map(
        () =>
          `<button class="p-2 rounded hover:bg-gray-100" style="color:${COLORS.folderIcon};"><i data-lucide="folder" class="w-[17px] h-[17px]"></i></button>`
      )
      .join("")}
  </div>`;
}

function renderSecondary() {
  const desktopSlot = document.getElementById("secondary-slot");
  desktopSlot.innerHTML = state.secondaryCollapsed ? secondarySidebarCollapsedHTML() : secondarySidebarExpandedHTML(false);

  const drawerSlot = document.getElementById("drawer-secondary-slot");
  drawerSlot.innerHTML = secondarySidebarExpandedHTML(true);

  refreshIcons();
}

/* --------------------------------------------------------------------
   Top nav tabs
-------------------------------------------------------------------- */
function renderTopTabs() {
  const nav = document.getElementById("top-tabs");
  nav.innerHTML = TOP_TABS.map((t) => {
    const active = state.activeTopTab === t;
    return `
      <button data-top-tab="${t}" class="relative h-full flex items-center text-[14px] whitespace-nowrap ${
        active ? "text-white font-medium" : "text-gray-300 hover:text-white"
      }">
        ${t}
        ${active ? '<span class="absolute left-0 right-0 bottom-0 h-[2px] bg-blue-500 rounded-full"></span>' : ""}
      </button>`;
  }).join("");
}

/* --------------------------------------------------------------------
   Stat cards
-------------------------------------------------------------------- */
function renderStatCards() {
  const container = document.getElementById("stat-cards");
  container.innerHTML = STATS.map((s) => {
    const active = state.activeStat === s.label;
    return `
      <button data-stat="${s.label}" class="bg-white rounded-lg shadow-sm border p-5 min-w-0 text-left transition-all hover:shadow-md ${
        active ? "ring-2 ring-blue-400" : ""
      }" style="border-color:${COLORS.cardBorder};">
        <div class="text-[13px] truncate" style="color:${COLORS.textSecondary};">${s.label}</div>
        <div class="text-[26px] font-bold mt-2" style="color:${COLORS.textPrimary};">${s.value}</div>
      </button>`;
  }).join("");
}

/* --------------------------------------------------------------------
   Table cards
-------------------------------------------------------------------- */
function tableCardHTML(table, idx) {
  const ts = state.tableState[idx];
  const sortLabel = ts.sortDir === "asc" ? "Sorted A–Z" : ts.sortDir === "desc" ? "Sorted Z–A" : "Sort";
  const cols = table.columns
    .filter((c) => ts.visibleCols[c])
    .map((c) => `<span class="text-[12px] font-medium text-gray-500">${c}</span>`)
    .join("");

  const colMenuItems = table.columns
    .map(
      (c) => `
      <button class="w-full flex items-center gap-2.5 px-3.5 py-2 text-[13px] text-gray-700 hover:bg-gray-50 col-toggle" data-table="${idx}" data-col="${c}">
        <span class="w-4 h-4 rounded border flex items-center justify-center ${
          ts.visibleCols[c] ? "bg-blue-500 border-blue-500" : "border-gray-300"
        }">
          ${ts.visibleCols[c] ? '<i data-lucide="check" class="w-[11px] h-[11px] text-white"></i>' : ""}
        </span>
        ${c}
      </button>`
    )
    .join("");

  return `
  <div class="bg-white rounded-lg shadow-sm border flex flex-col min-w-0" style="border-color:${COLORS.cardBorder};">
    <div class="flex items-center justify-between px-5 pt-4 pb-2">
      <h2 class="text-[15px] font-bold" style="color:${COLORS.textPrimary};">${table.title}</h2>
    </div>
    <div class="px-5 pb-2">
      <button data-sort-toggle="${idx}" class="flex items-center gap-1.5 text-[12px] hover:text-blue-600 ${
        ts.sortDir ? "text-blue-600 font-medium" : "text-gray-500"
      }">
        <i data-lucide="arrow-up-down" class="w-[13px] h-[13px]"></i>
        ${sortLabel}
      </button>
    </div>
    <div class="flex items-center justify-between border-y px-5 py-2.5 bg-gray-50/60 relative" style="border-color:${COLORS.cardBorder};">
      <div class="flex items-center gap-8">${cols}</div>
      <button data-colmenu-toggle="${idx}" class="text-gray-400 hover:text-gray-600">
        <i data-lucide="sliders-horizontal" class="w-[15px] h-[15px]"></i>
      </button>
      <div data-colmenu="${idx}" class="dropdown-menu hidden absolute right-0 top-10 z-50 bg-white rounded-lg border shadow-lg py-1.5 w-44" style="border-color:${COLORS.cardBorder};">
        <div class="px-3.5 py-1.5 text-[11px] uppercase tracking-wide text-gray-400">Show columns</div>
        ${colMenuItems}
      </div>
    </div>
    <div class="flex-1 flex flex-col ${table.rows && table.rows.length ? '' : 'items-center justify-center py-14'}">
      ${
        table.rows && table.rows.length
          ? table.rows.map((r) => `
            <div class="flex items-center justify-between px-5 py-2.5 border-b last:border-b-0 text-[13px]" style="border-color:${COLORS.cardBorder};">
              <span class="font-medium text-gray-700">${r.col1}</span>
              <span class="text-gray-500">${r.col2}</span>
            </div>`).join("")
          : `<span class="text-[13px] italic" style="color:${COLORS.placeholder};">${table.emptyText}</span>`
      }
    </div>
  </div>`;
}

function renderTableCards() {
  const container = document.getElementById("table-cards");
  container.innerHTML = TABLES.map((t, i) => tableCardHTML(t, i)).join("");
  refreshIcons();
}

/* --------------------------------------------------------------------
   Bottom bar panel + chat
-------------------------------------------------------------------- */
function renderBottomPanel() {
  const panelEl = document.getElementById("bottom-panel");
  if (!state.bottomPanel) {
    panelEl.classList.add("hidden");
    return;
  }
  panelEl.classList.remove("hidden");
  const titleEl = document.getElementById("bottom-panel-title");
  const itemsEl = document.getElementById("bottom-panel-items");

  const map = { unread: ["Unread Chats", UNREAD_ITEMS], channels: ["Channels", CHANNEL_ITEMS], contacts: ["Contacts", CONTACT_ITEMS] };
  const [title, items] = map[state.bottomPanel];
  titleEl.textContent = title;
  itemsEl.innerHTML = items
    .map((item) => `<div class="px-4 py-2.5 text-[13px] text-gray-600 hover:bg-gray-50 border-b border-gray-50">${item}</div>`)
    .join("");
}

function renderChat() {
  const panel = document.getElementById("chat-panel");
  const messagesEl = document.getElementById("chat-messages");
  if (state.chatMessages.length === 0) {
    panel.classList.add("hidden");
    return;
  }
  panel.classList.remove("hidden");
  messagesEl.innerHTML = state.chatMessages
    .map((m) => `<div class="px-4 py-2 text-[13px] text-gray-700"><span class="inline-block bg-blue-50 text-blue-700 rounded-lg px-3 py-1.5">${escapeHTML(m)}</span></div>`)
    .join("");
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function escapeHTML(str) {
  const d = document.createElement("div");
  d.textContent = str;
  return d.innerHTML;
}

function renderUnreadBadge() {
  const badge = document.getElementById("unread-badge");
  if (state.unreadCount > 0) {
    badge.textContent = state.unreadCount;
    badge.classList.remove("hidden");
  } else {
    badge.classList.add("hidden");
  }
}

/* --------------------------------------------------------------------
   Mobile drawer
-------------------------------------------------------------------- */
function renderDrawer() {
  const backdrop = document.getElementById("drawer-backdrop");
  const drawer = document.getElementById("mobile-drawer");
  if (state.mobileDrawerOpen) {
    backdrop.classList.remove("hidden");
    drawer.style.display = "block";
  } else {
    backdrop.classList.add("hidden");
    drawer.style.display = "none";
  }
}

/* --------------------------------------------------------------------
   Live viewport badge
-------------------------------------------------------------------- */
function updateViewportBadge() {
  const w = window.innerWidth;
  const h = window.innerHeight;
  let bp = "Mobile";
  if (w >= 1280) bp = "Desktop XL";
  else if (w >= 1024) bp = "Desktop";
  else if (w >= 768) bp = "Tablet";
  else if (w >= 640) bp = "Mobile L";

  document.getElementById("vp-size").textContent = `${w}×${h}px`;
  document.getElementById("vp-breakpoint").textContent = bp;

  if (w >= 1024 && state.mobileDrawerOpen) {
    state.mobileDrawerOpen = false;
    renderDrawer();
  }
}

/* --------------------------------------------------------------------
   Event wiring (delegated where possible so it works for elements
   that get re-rendered, and for both desktop + mobile drawer copies)
-------------------------------------------------------------------- */
function wireStaticEvents() {
  // top nav dropdown triggers
  const triggers = [
    ["btn-search", "menu-search"],
    ["btn-add", "menu-add"],
    ["btn-bell", "menu-bell"],
    ["btn-gear", "menu-gear"],
    ["btn-avatar", "menu-avatar"],
    ["btn-home-dropdown", "menu-home"],
    ["btn-welcome-more", "menu-welcome-more"],
  ];
  triggers.forEach(([btnId, menuId]) => {
    document.getElementById(btnId).addEventListener("click", (e) => {
      e.stopPropagation();
      const menu = document.getElementById(menuId);
      const willOpen = menu.classList.contains("hidden");
      closeAllDropdowns();
      if (willOpen) menu.classList.remove("hidden");
    });
  });

  // close all dropdowns on outside click
  document.addEventListener("click", () => closeAllDropdowns());
  document.querySelectorAll(".dropdown-menu").forEach((m) => m.addEventListener("click", (e) => e.stopPropagation()));

  // home dropdown option select
  document.getElementById("menu-home").addEventListener("click", (e) => {
    const opt = e.target.closest(".home-option");
    if (!opt) return;
    state.currentHome = opt.dataset.home;
    document.getElementById("current-home-label").textContent = state.currentHome;
    document.querySelectorAll(".home-option .check-icon").forEach((icon) => {
      icon.classList.toggle("hidden", icon.closest(".home-option").dataset.home !== state.currentHome);
    });
    closeAllDropdowns();
  });

  // refresh spin
  document.getElementById("btn-refresh").addEventListener("click", () => {
    const icon = document.querySelector("#btn-refresh i");
    icon.classList.add("animate-spin");
    setTimeout(() => icon.classList.remove("animate-spin"), 800);
  });

  // mobile menu open / close
  document.getElementById("mobile-menu-btn").addEventListener("click", (e) => {
    e.stopPropagation();
    state.mobileDrawerOpen = true;
    renderDrawer();
  });
  document.getElementById("drawer-close").addEventListener("click", () => {
    state.mobileDrawerOpen = false;
    renderDrawer();
  });
  document.getElementById("drawer-backdrop").addEventListener("click", () => {
    state.mobileDrawerOpen = false;
    renderDrawer();
  });

  // top tabs (event delegation, tabs are re-rendered)
  document.getElementById("top-tabs").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-top-tab]");
    if (!btn) return;
    state.activeTopTab = btn.dataset.topTab;
    renderTopTabs();
  });

  // rail buttons — delegate on both slots (content is re-rendered)
  ["rail-slot", "drawer-rail-slot"].forEach((slotId) => {
    document.getElementById(slotId).addEventListener("click", (e) => {
      const btn = e.target.closest("[data-rail]");
      if (!btn) return;
      state.activeRail = btn.dataset.rail;
      renderRail();
    });
  });

  // secondary sidebar — delegate on both slots
  ["secondary-slot", "drawer-secondary-slot"].forEach((slotId) => {
    const container = document.getElementById(slotId);
    container.addEventListener("click", (e) => {
      e.stopPropagation();

      if (e.target.closest("[data-collapse-sidebar]")) {
        state.secondaryCollapsed = true;
        renderSecondary();
        return;
      }
      if (e.target.closest("[data-expand-sidebar]")) {
        state.secondaryCollapsed = false;
        renderSecondary();
        return;
      }
      if (e.target.closest("[data-module-toggle]") && !e.target.closest("[data-more-toggle]")) {
        const menu = container.querySelector("[data-module-menu]");
        const willOpen = menu.classList.contains("hidden");
        closeAllDropdowns();
        if (willOpen) menu.classList.remove("hidden");
        return;
      }
      if (e.target.closest("[data-more-toggle]")) {
        const menu = container.querySelector("[data-more-menu]");
        const willOpen = menu.classList.contains("hidden");
        closeAllDropdowns();
        if (willOpen) menu.classList.remove("hidden");
        return;
      }
      const modOpt = e.target.closest(".module-option");
      if (modOpt) {
        state.currentModule = modOpt.dataset.module;
        renderSecondary();
        return;
      }
      if (e.target.closest("[data-nav-clear]")) {
        state.navQuery = "";
        renderSecondary();
        return;
      }
      const navToggle = e.target.closest("[data-nav-toggle]");
      if (navToggle) {
        const label = navToggle.dataset.navToggle;
        state.navExpanded[label] = !state.navExpanded[label];
        renderSecondary();
        return;
      }
    });

    container.addEventListener("input", (e) => {
      if (e.target.matches("[data-nav-search]")) {
        state.navQuery = e.target.value;
        renderSecondary();
        // refocus + move cursor to end since we re-render the input
        const input = document.querySelector(`#${slotId} [data-nav-search]`);
        if (input) {
          input.focus();
          input.selectionStart = input.selectionEnd = input.value.length;
        }
      }
    });
  });

  // stat cards
  document.getElementById("stat-cards").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-stat]");
    if (!btn) return;
    const label = btn.dataset.stat;
    state.activeStat = state.activeStat === label ? null : label;
    renderStatCards();
  });

  // table cards (sort / column menu)
  document.getElementById("table-cards").addEventListener("click", (e) => {
    e.stopPropagation();
    const sortBtn = e.target.closest("[data-sort-toggle]");
    if (sortBtn) {
      const idx = +sortBtn.dataset.sortToggle;
      const ts = state.tableState[idx];
      ts.sortDir = ts.sortDir === null ? "asc" : ts.sortDir === "asc" ? "desc" : null;
      renderTableCards();
      return;
    }
    const colMenuBtn = e.target.closest("[data-colmenu-toggle]");
    if (colMenuBtn) {
      const idx = colMenuBtn.dataset.colmenuToggle;
      const menu = document.querySelector(`[data-colmenu="${idx}"]`);
      const willOpen = menu.classList.contains("hidden");
      closeAllDropdowns();
      if (willOpen) menu.classList.remove("hidden");
      return;
    }
    const colToggle = e.target.closest(".col-toggle");
    if (colToggle) {
      const idx = +colToggle.dataset.table;
      const col = colToggle.dataset.col;
      state.tableState[idx].visibleCols[col] = !state.tableState[idx].visibleCols[col];
      renderTableCards();
      // reopen the same column menu after re-render
      const menu = document.querySelector(`[data-colmenu="${idx}"]`);
      if (menu) menu.classList.remove("hidden");
      return;
    }
  });

  // bottom bar tabs
  document.getElementById("tab-unread").addEventListener("click", (e) => {
    e.stopPropagation();
    state.bottomPanel = state.bottomPanel === "unread" ? null : "unread";
    state.unreadCount = 0;
    renderUnreadBadge();
    renderBottomPanel();
  });
  document.getElementById("tab-channels").addEventListener("click", (e) => {
    e.stopPropagation();
    state.bottomPanel = state.bottomPanel === "channels" ? null : "channels";
    renderBottomPanel();
  });
  document.getElementById("tab-contacts").addEventListener("click", (e) => {
    e.stopPropagation();
    state.bottomPanel = state.bottomPanel === "contacts" ? null : "contacts";
    renderBottomPanel();
  });
  document.getElementById("bottom-panel").addEventListener("click", (e) => e.stopPropagation());

  // smart chat
  function sendChat() {
    const input = document.getElementById("chat-input");
    const val = input.value.trim();
    if (!val) return;
    state.chatMessages.push(val);
    input.value = "";
    renderChat();
  }
  document.getElementById("btn-chat-send").addEventListener("click", sendChat);
  document.getElementById("chat-input").addEventListener("keydown", (e) => {
    if (e.key === "Enter") sendChat();
  });
  document.getElementById("btn-chat-trash").addEventListener("click", () => {
    state.chatMessages = [];
    renderChat();
  });
  document.getElementById("chat-clear").addEventListener("click", () => {
    state.chatMessages = [];
    renderChat();
  });
  document.getElementById("chat-panel").addEventListener("click", (e) => e.stopPropagation());

  // viewport badge live updates
  window.addEventListener("resize", updateViewportBadge);
}

/* --------------------------------------------------------------------
   Boot
-------------------------------------------------------------------- */
function init() {
  renderRail();
  renderSecondary();
  renderTopTabs();
  renderStatCards();
  renderTableCards();
  renderUnreadBadge();
  renderBottomPanel();
  renderChat();
  renderDrawer();
  updateViewportBadge();
  wireStaticEvents();
  refreshIcons();
}

document.addEventListener("DOMContentLoaded", init);
