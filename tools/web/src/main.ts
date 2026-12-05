import { Button, Gamepad } from "@rbuljan/gamepad";
import { primaryInput } from "detect-it";
import { Dexie, type EntityTable } from "dexie";
import fetchProgress from "fetch-progress";
import { toBase64 } from "js-base64";
import { Nostalgist } from "nostalgist";
import ProgressBar from "progressbar.js";
import { Spinner } from "spin.js";

const CORE_NAME = "mkxp-z";

// Registro en pantalla, con ?log en la direccion: lo que escribe el motor (y los errores) en una esquina, y la memoria que usa, para ver
// por que se cuelga en el iPhone/iPad, donde no hay consola
const logBox = new URLSearchParams(location.search).has("log")
  ? document.body.appendChild(document.createElement("pre"))
  : null;
const logLines: string[] = [];
const wasmMemories: WebAssembly.Memory[] = [];
let logMem = "";
const logShow = () => {
  if (logBox !== null) logBox.textContent = logMem + "\n" + logLines.join("\n");
};
if (logBox !== null) {
  logBox.style.cssText =
    "position:fixed;left:0;top:0;z-index:99999;margin:0;padding:4px;max-width:100vw;max-height:50vh;overflow:hidden;" +
    "font:10px/1.2 monospace;color:#bfe;background:rgba(0,0,0,.7);pointer-events:none;white-space:pre-wrap;word-break:break-all";
  const keep =
    (tag: string, orig: (...a: unknown[]) => void) =>
    (...args: unknown[]) => {
      orig(...args);
      logLines.push(tag + args.map(String).join(" ").slice(0, 200));
      if (logLines.length > 40) logLines.shift();
      logShow();
    };
  const Memory = WebAssembly.Memory; // (la del motor no se ve desde fuera: se apunta al crearla)
  WebAssembly.Memory = class extends Memory {
    constructor(desc: WebAssembly.MemoryDescriptor) {
      super(desc);
      wasmMemories.push(this);
    }
  };
  console.log = keep("", console.log.bind(console));
  console.warn = keep("! ", console.warn.bind(console));
  console.error = keep("!! ", console.error.bind(console));
  window.addEventListener("error", (e) =>
    console.error("ERROR", e.message, e.filename, e.lineno),
  );
  window.addEventListener("unhandledrejection", (e) =>
    console.error("ERROR (promesa)", String(e.reason)),
  );
}

// (se recoge cuanto antes: el navegador lo manda una vez, al ver que la pagina se puede instalar; lo usa la pantalla de "Instalar")
let installEvent: (Event & { prompt: () => Promise<unknown> }) | null = null;
// (sin el, la pantalla de "Instalar" explica como hacerlo a mano; con el, el menu de los tres puntos tambien ofrece instalar)
const installItem = document.querySelector<HTMLElement>(
  '[data-action="install"]',
)!;
window.addEventListener("beforeinstallprompt", (ev) => {
  ev.preventDefault();
  installEvent = ev as Event & { prompt: () => Promise<unknown> };
  installItem.style.display = "block";
  document.getElementById("install-hint")!.style.display = "none";
});
window.addEventListener("appinstalled", () => {
  installEvent = null;
  installItem.style.display = "none";
});
const installApp = () => {
  installEvent?.prompt().catch(() => {});
  installEvent = null; // (solo sirve una vez)
  installItem.style.display = "none";
};

// iPhone/iPad (Safari y Chrome, los dos con el motor de Safari): el sonido solo arranca si se reanuda dentro de un toque o una tecla, y
// el motor lo pide despues, desde su hilo, cuando ya no cuenta como gesto: sin sonido nunca, y el juego se quedaba colgado al primer
// boton. Se apunta cada AudioContext que crea y se reanuda aqui mismo, en el gesto
const audioContexts: AudioContext[] = [];
window.AudioContext = class extends window.AudioContext {
  constructor(options?: AudioContextOptions) {
    super(options);
    audioContexts.push(this);
  }
};
(window as Window & { webkitAudioContext?: unknown }).webkitAudioContext =
  window.AudioContext;
const resumeAudio = () => {
  for (const ctx of audioContexts) {
    if (ctx.state !== "running") ctx.resume().catch(() => {});
  }
};
for (const e of ["touchstart", "touchend", "mousedown", "keydown"]) {
  window.addEventListener(e, resumeAudio, { capture: true });
}

// iPhone/iPad (Safari y Chrome, los dos con el motor de Safari): el sonido del motor (una AudioWorklet con la memoria compartida) se crea al
// primer boton y ahi el juego se quedaba colgado: sin sonido de serie; en el menu de los tres puntos se puede probar (reinicia la pagina)
const isIOS =
  /iPad|iPhone|iPod/.test(navigator.userAgent) ||
  (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
const soundOn = !isIOS || localStorage.getItem("mg sonido") === "1";

// True if RetroArch was built with OPFS support by passing
// `HAVE_THREADS=1 PROXY_TO_PTHREAD=1 HAVE_AUDIOWORKLET=1 HAVE_RWEBAUDIO=0 HAVE_AL=0 HAVE_WASMFS=1 HAVE_EXTRA_WASMFS=1`
// when building RetroArch and building the core with `-pthread`, otherwise false.
// It's highly recommended to build with OPFS support because it allows loading downloaded games/RTPs directly from the disk instead of loading the entire game/RTP into memory.
const HAVE_OPFS =
  typeof import.meta.env.VITE_HAVE_OPFS !== "string" ||
  import.meta.env.VITE_HAVE_OPFS !== "false";

const REQUIRE_OPFS =
  HAVE_OPFS &&
  (typeof import.meta.env.VITE_REQUIRE_OPFS !== "string" ||
    import.meta.env.VITE_REQUIRE_OPFS !== "false");

const CORE_JS_PATH = new URL(
  import.meta.env.VITE_CORE_JS_PATH,
  location.href,
).toString();
const CORE_WASM_PATH = new URL(
  import.meta.env.VITE_CORE_WASM_PATH,
  location.href,
).toString();
const GAME_PATH =
  typeof import.meta.env.VITE_GAME_PATH === "string"
    ? new URL(import.meta.env.VITE_GAME_PATH, location.href).toString()
    : null;
const RTP_PATH =
  typeof import.meta.env.VITE_RTP_PATH === "string"
    ? new URL(import.meta.env.VITE_RTP_PATH, location.href).toString()
    : null;

const CORE_JS_SIZE = parseInt(import.meta.env.VITE_CORE_JS_SIZE);
const GAME_PARTS = parseInt(import.meta.env.VITE_GAME_PARTS ?? "1");
const CORE_WASM_SIZE = parseInt(import.meta.env.VITE_CORE_WASM_SIZE);
const GAME_SIZE = parseInt(import.meta.env.VITE_GAME_SIZE);
const RTP_SIZE = parseInt(import.meta.env.VITE_RTP_SIZE);

const CORE_JS_HASH =
  typeof import.meta.env.VITE_CORE_JS_HASH === "string"
    ? import.meta.env.VITE_CORE_JS_HASH
    : "";
const CORE_WASM_HASH =
  typeof import.meta.env.VITE_CORE_WASM_HASH === "string"
    ? import.meta.env.VITE_CORE_WASM_HASH
    : "";
const GAME_HASH =
  typeof import.meta.env.VITE_GAME_HASH === "string"
    ? import.meta.env.VITE_GAME_HASH
    : "";
const RTP_HASH =
  typeof import.meta.env.VITE_RTP_HASH === "string"
    ? import.meta.env.VITE_RTP_HASH
    : "";

const XP_CONTROLS =
  typeof import.meta.env.VITE_XP_CONTROLS !== "string" ||
  import.meta.env.VITE_XP_CONTROLS !== "false";

const GAME_NAME =
  typeof import.meta.env.VITE_GAME_NAME === "string"
    ? import.meta.env.VITE_GAME_NAME
    : null;

// This can be arbitrary but needs to have at least two path elements when using OPFS
const PERSISTENT_DIRECTORY = "/nostalgist/persistent";

// These can be arbitrary subdirectories of the persistent directory
const SAVE_DIRECTORY = PERSISTENT_DIRECTORY + "/saves/" + CORE_NAME;
const STATE_DIRECTORY = PERSISTENT_DIRECTORY + "/states/" + CORE_NAME;
const OPFS_SYSTEM_DIRECTORY = PERSISTENT_DIRECTORY + "/system/" + CORE_NAME;

const GAME_OPFS_PATH =
  GAME_PATH === null ? null : toBase64(GAME_PATH, true) + ".mkxpz";
const RTP_OPFS_PATH =
  RTP_PATH === null
    ? null
    : OPFS_SYSTEM_DIRECTORY.slice(PERSISTENT_DIRECTORY.length) +
      "/mkxp-z/RTP/" +
      RTP_PATH.split("/").slice(-1)[0];

if (GAME_NAME !== null) {
  document.title = GAME_NAME;
}

const spinner = new Spinner({
  color: "#fff",
});
const spinnerTarget = document.getElementById("spinner-target");
if (spinnerTarget !== null) {
  spinner.spin(spinnerTarget);
}

const progressbarTarget = document.getElementById("progressbar-target");
const bar = new ProgressBar.Circle(progressbarTarget, {
  color: "#fff",
  strokeWidth: 6.0,
  step: (_, bar) => {
    const text = Math.round(bar.value() * 100) + "%";
    // @ts-expect-error The type of `bar` is set incorrectly by @types/progressbar.js
    bar.setText(text);
  },
});
bar.text!.style.fontSize = "20px";

// Pokemon Metal Gear: lo que se esta haciendo, bajo la rueda (descargando, guardando, preparando, cargando)
const statusEl = document.getElementById("loading")!;
const status = (text: string | null) => {
  statusEl.textContent = text ?? "";
  statusEl.style.display = text === null ? "none" : "flex";
};

let currentBytes = 0;
let totalBytes = 0;

const updateBar = () => {
  bar.set(
    isNaN(totalBytes) || !isFinite(totalBytes) || totalBytes === 0
      ? 0
      : currentBytes / totalBytes,
  );
};

// Disable bfcache because it may undo the loading of the game (e.g. when the user refreshes the page in Chromium after the game successfully loads)
window.addEventListener("pageshow", (ev) => {
  if (ev.persisted) {
    location.reload();
  }
});

// Multithreaded WebAssembly requires a secure context
if (!window.isSecureContext) {
  alert("This site only works if served over HTTPS.");
  throw "Not a secure context";
}

// Wait for coi-serviceworker.js to load
if (!window.crossOriginIsolated) {
  if (!("serviceWorker" in navigator)) {
    alert(
      "Your browser does not support service workers in private browsing mode. Either exit private browsing mode or try private browsing mode in a different browser.",
    );
    throw "Service workers are not available";
  }
  if (navigator.serviceWorker.controller === null) {
    throw "coi-serviceworker.js is not ready yet";
  }
}
const sessionStorageKey =
  "nostalgist status for " + CORE_NAME + " @ " + location.href;
if (window.sessionStorage.getItem(sessionStorageKey) !== "ready") {
  window.sessionStorage.setItem(sessionStorageKey, "ready");
  location.reload();
  throw "Reloading once to make coi-serviceworker.js less flaky";
}
if (!window.crossOriginIsolated) {
  // (unas pocas veces: si el navegador no lo consigue, se avisa en vez de recargar sin fin)
  const tries = Number(sessionStorage.getItem("mg recargas") ?? 0);
  if (tries >= 3) {
    status(
      "Este navegador no puede abrir el juego. Prueba con Chrome, Edge, Firefox o Safari al día.",
    );
    spinner.stop();
    throw "Cross-origin isolation is not enabled";
  }
  sessionStorage.setItem("mg recargas", String(tries + 1));
  console.error(
    "Cross-origin isolation is not enabled; reloading to enable it",
  );
  location.reload();
  throw "Reloading to enable cross-origin isolation";
}
sessionStorage.removeItem("mg recargas");

const opfs = !HAVE_OPFS
  ? null
  : await (async () => {
      try {
        return await navigator.storage.getDirectory();
      } catch (err) {
        if (REQUIRE_OPFS) {
          alert(
            "Your browser does not support OPFS in private browsing mode. Either exit private browsing mode or try private browsing mode in a different browser.",
          );
          throw err;
        } else {
          // Fall back to not using OPFS
          console.error(err);
          return null;
        }
      }
    })();

const fetchWithCache = async (
  size: number,
  hash: string,
  path: string,
  opfsPath?: string,
  allowStale = false,
) => {
  totalBytes += size;
  updateBar();

  let blob: Blob | undefined = undefined;
  let blobSource: "fetch" | "indexeddb" | "opfs" = "fetch";

  const db = new Dexie("nostalgist cache for " + CORE_NAME) as Dexie & {
    cache: EntityTable<
      {
        path: string;
        blob: Blob | null;
        hash: string;
      },
      "path"
    >;
  };
  db.version(2).stores({
    cache: "path",
  });

  try {
    // Try restoring the blob from IndexedDB and OPFS
    try {
      const result = await db.cache.get(path);
      if (result !== undefined && (allowStale || result.hash === hash)) {
        if (result.blob !== null) {
          blobSource = "indexeddb";
          blob = result.blob;
        } else if (opfs !== null && opfsPath !== undefined) {
          let directory = opfs;
          const elements = opfsPath
            .split("/")
            .filter((element) => element.length !== 0);
          if (elements.length > 0) {
            for (const element of elements.slice(0, -1)) {
              directory = await directory.getDirectoryHandle(element, {
                create: true,
              });
            }
            const fileHandle = await directory.getFileHandle(
              elements.slice(-1)[0],
            );
            const fileBlob = await fileHandle.getFile();
            if (allowStale || fileBlob.size === size) {
              blobSource = "opfs";
              blob = fileBlob;
            }
          }
        }
      }
    } catch (err) {
      console.error(err);
    }

    // If the blob is not cached, fetch it instead
    if (blob === undefined) {
      status("Descargando el juego…");
      // Pokemon Metal Gear: el juego va en partes (GitHub no admite archivos de mas de 100 MB): <ruta>.001, .002...
      const parts = path === GAME_PATH && GAME_PARTS > 1 ? GAME_PARTS : 1;
      const urls =
        parts > 1
          ? Array.from(
              { length: parts },
              (_, i) => path + "." + String(i + 1).padStart(3, "0"),
            )
          : [path];
      const blobs: Blob[] = [];
      for (const url of urls) {
        let fetchedBytes = 0;
        const response = await fetch(url).then(
          fetchProgress({
            onProgress: (progress) => {
              currentBytes += progress.transferred - fetchedBytes;
              fetchedBytes = progress.transferred;
              updateBar();
              if (progressbarTarget !== null) {
                spinner.stop();
                progressbarTarget.style.display = "initial";
              }
            },
          }),
        );
        if (!response.ok) {
          throw new Error(
            "No se pudo descargar " + url + ": " + response.status,
          );
        }
        blobs.push(await response.blob());
      }
      blob = blobs.length === 1 ? blobs[0] : new Blob(blobs);
    } else {
      currentBytes += size;
      updateBar();
    }

    // Store the blob into IndexedDB and OPFS if needed
    if (
      blobSource !==
      (opfs !== null && opfsPath !== undefined ? "opfs" : "indexeddb")
    ) {
      try {
        await db.cache.put({
          path,
          blob: opfs !== null && opfsPath !== undefined ? null : blob,
          hash,
        });
      } catch (err) {
        console.error(err);
      }

      if (opfs !== null && opfsPath !== undefined) {
        status("Guardándolo en el dispositivo…");
        try {
          let directory = opfs;
          const elements = opfsPath
            .split("/")
            .filter((element) => element.length !== 0);
          if (elements.length > 0) {
            for (const element of elements.slice(0, -1)) {
              directory = await directory.getDirectoryHandle(element, {
                create: true,
              });
            }
            const fileHandle = await directory.getFileHandle(
              elements.slice(-1)[0],
              { create: true },
            );
            const fileStream = await fileHandle.createWritable();
            await fileStream.write(blob);
            await fileStream.close();
            blob = await fileHandle.getFile();
          }
        } catch (err) {
          console.error(err);
        }
      }
    }

    return blob;
  } finally {
    db.close();
  }
};

// Pokemon Metal Gear: la primera vez, una pantalla con "Instalar": descarga el juego y, si el navegador deja, instala la pagina como app
// (beforeinstallprompt: Chrome y Edge; en los demas, solo descarga). Una vez descargada esta version, ya no sale
const installedKey = "mg instalado " + GAME_HASH;
let skipUpdate = false;
if (localStorage.getItem(installedKey) === null) {
  spinner.stop();
  const box = document.getElementById("install")!;
  const wasInstalled = Object.keys(localStorage).some((k) =>
    k.startsWith("mg instalado "),
  );
  if (wasInstalled) {
    document.getElementById("install-button")!.textContent = "Actualizar";
    document.getElementById("skip-update-button")!.style.display =
      "inline-block";
  }
  document.getElementById("install-size")!.textContent = String(
    Math.round(GAME_SIZE / 1e6),
  );
  const isStandalone = Boolean(
    (navigator as Navigator & { standalone?: boolean }).standalone,
  );
  const hint = document.getElementById("install-hint")!;
  if (wasInstalled) {
    // (actualizar: ya lo tiene)
  } else if (isIOS && !isStandalone) {
    hint.textContent =
      "En iPhone/iPad: pulsa Compartir → «Añadir a pantalla de inicio»";
    hint.style.display = "block";
  } else if (
    !matchMedia("(display-mode: fullscreen), (display-mode: standalone)")
      .matches &&
    matchMedia("(pointer: coarse)").matches
  ) {
    // Android sin el aviso de instalar del navegador (Firefox, Samsung Internet, el de Xiaomi...), o el enlace abierto dentro de otra
    // app (WhatsApp, Telegram, Instagram...): se instala a mano; si el aviso llega (Chrome tarda un poco), la pista se quita sola
    setTimeout(() => {
      if (installEvent !== null) return;
      hint.textContent = /; wv\)|FBAN|FBAV|Instagram|Telegram|Line\//.test(
        navigator.userAgent,
      )
        ? "Para tenerlo como app, ábrelo en Chrome (menú ⋮ → «Abrir en el navegador»)"
        : "Para tenerlo como app: menú del navegador → «Instalar» o «Añadir a pantalla de inicio»";
      hint.style.display = "block";
    }, 2000);
  }
  box.style.display = "flex";
  await new Promise<void>((resolve) => {
    document.getElementById("install-button")!.addEventListener(
      "click",
      () => {
        installApp();
        // que el navegador no borre el juego si le falta espacio
        navigator.storage.persist?.().catch(() => {});
        resolve();
      },
      { once: true },
    );
    if (wasInstalled) {
      document.getElementById("skip-update-button")!.addEventListener(
        "click",
        () => {
          skipUpdate = true;
          resolve();
        },
        { once: true },
      );
    }
  });
  box.style.display = "none";
  if (spinnerTarget !== null) {
    spinner.spin(spinnerTarget);
  }
}

const fetched = await Promise.all([
  fetchWithCache(
    CORE_JS_SIZE,
    CORE_JS_HASH,
    CORE_JS_PATH,
    undefined,
    skipUpdate,
  ),
  fetchWithCache(
    CORE_WASM_SIZE,
    CORE_WASM_HASH,
    CORE_WASM_PATH,
    undefined,
    skipUpdate,
  ),
  GAME_PATH === null
    ? null
    : fetchWithCache(
        GAME_SIZE,
        GAME_HASH,
        GAME_PATH,
        GAME_OPFS_PATH ?? undefined,
        skipUpdate,
      ),
  RTP_PATH === null
    ? null
    : fetchWithCache(
        RTP_SIZE,
        RTP_HASH,
        RTP_PATH,
        RTP_OPFS_PATH ?? undefined,
        skipUpdate,
      ),
]);

if (!skipUpdate) {
  localStorage.setItem(installedKey, "1");
}

// (se suelta en cuanto esta en el motor: en el iPhone no cabe dos veces en memoria)
const [coreJsBlob, coreWasmBlob, , rtpBlob] = fetched;
let gameBlob: Blob | null = fetched[2];
fetched[2] = null;
const GAME_FILE =
  GAME_PATH === null ? null : toBase64(GAME_PATH, true) + ".mkxpz";

const touch =
  primaryInput === "touch" || window.matchMedia("(pointer: coarse)").matches;

status("Preparando…");
const nostalgist = await Nostalgist.prepare({
  core: {
    name: CORE_NAME,
    js: coreJsBlob,
    wasm: coreWasmBlob,
  },
  rom:
    // Pokemon Metal Gear: el juego, en memoria aunque haya OPFS (abrir el zip desde OPFS, con sus 23.000 archivos, no acaba en el movil);
    // OPFS sigue para guardar la copia descargada y las partidas. Aqui va vacio y se llena en beforeLaunch, a trozos: Nostalgist lo
    // copiaba entero cuatro o cinco veces (2 GB para 413 MB) y en el iPhone Safari cerraba la pagina
    GAME_FILE === null || gameBlob === null
      ? undefined
      : { fileName: GAME_FILE, fileContent: new Blob([]) },
  bios:
    opfs !== null || rtpBlob === null
      ? undefined
      : {
          fileName: "RTP.mkxpz",
          fileContent: rtpBlob,
        },
  beforeLaunch: async (n: Nostalgist) => {
    if (GAME_FILE === null || gameBlob === null) return;
    const FS = n.getEmscriptenFS();
    const stream = FS.open(
      "/home/web_user/retroarch/userdata/content/" + GAME_FILE,
      "w",
    );
    // (el tamaño final, de una vez: si no, el archivo crece a saltos, doblando su reserva, y deja la memoria del motor en 1,6 GB)
    FS.ftruncate(stream.fd, gameBlob.size);
    const CHUNK = 16 << 20;
    for (let off = 0; off < gameBlob.size; off += CHUNK) {
      const buf = new Uint8Array(
        await gameBlob.slice(off, off + CHUNK).arrayBuffer(),
      );
      FS.write(stream, buf, 0, buf.length);
    }
    FS.close(stream);
    gameBlob = null;
  },
  emscriptenModule: {
    preRun: [
      (module) => {
        if (opfs !== null) {
          // Indicate to RetroArch that we want to enable OPFS support if it's supported
          module.ENV.OPFS_MOUNT = PERSISTENT_DIRECTORY;
        }
      },
    ],
  },
  element: "#nostalgist-canvas",
  retroarchConfig: {
    savefile_directory: SAVE_DIRECTORY,
    savestate_directory: STATE_DIRECTORY,
    system_directory:
      opfs !== null
        ? OPFS_SYSTEM_DIRECTORY
        : "/home/web_user/retroarch/userdata/system",
    log_verbosity: true,
    audio_enable: soundOn,
    libretro_log_level: import.meta.env.DEV ? 0 : 1,
    frontend_log_level: import.meta.env.DEV ? 0 : 1,
    input_toggle_fast_forward: "nul",
    input_hold_fast_forward: "nul",
    input_toggle_slowmotion: "nul",
    input_hold_slowmotion: "nul",
    // Pokemon Metal Gear: sin atajos en letras ni en el espacio (se escriben en los motes); Esc no cierra el juego
    input_exit_emulator: "nul",
    // ni los atajos de RetroArch que van en letras (P pausa, H reinicia, F pantalla completa, R rebobina, K, O, I, M, N, T, Y, U...)
    input_pause_toggle: "nul",
    input_frame_advance: "nul",
    input_rewind: "nul",
    input_reset: "nul",
    input_toggle_fullscreen: "nul",
    input_movie_record_toggle: "nul",
    input_netplay_game_watch: "nul",
    input_shader_next: "nul",
    input_shader_prev: "nul",
    input_shader_toggle: "nul",
    input_cheat_index_plus: "nul",
    input_cheat_index_minus: "nul",
    input_cheat_toggle: "nul",
    input_menu_toggle: "f1",
    input_save_state: "f2",
    input_load_state: "f4",
    input_state_slot_decrease: "f6",
    input_state_slot_increase: "f7",
    input_screenshot: "f8",
    input_player1_a: XP_CONTROLS ? "c" : "z",
    input_player1_b: "x",
    input_player1_x: XP_CONTROLS ? "z" : "shift",
    input_player1_y: "a",
    input_player1_l3: "s",
    input_player1_r3: "d",
    input_player1_l: "q",
    input_player1_r: "w",
    input_player1_l2: "ctrl",
    input_player1_r2: "rshift",
    input_player1_start: "alt",
  },
  retroarchCoreConfig: {
    "mkxp-z_saveStateSize": "256",
  },
});

if (opfs !== null) {
  // Create the save, state and system directories
  for (const directoryPath of [
    SAVE_DIRECTORY,
    STATE_DIRECTORY,
    OPFS_SYSTEM_DIRECTORY,
  ]) {
    let directory = opfs;
    for (const element of directoryPath
      .slice(PERSISTENT_DIRECTORY.length)
      .split("/")
      .filter((element) => element.length !== 0)) {
      directory = await directory.getDirectoryHandle(element, {
        create: true,
      });
    }
  }
} else {
  const fs: typeof FS & {
    filesystems?: {
      MEMFS: Emscripten.FileSystemType;
      IDBFS?: Emscripten.FileSystemType;
    };
  } = nostalgist.getEmscriptenFS();

  // Move the RTP to the correct path
  if (RTP_PATH !== null) {
    const system_directory = "/home/web_user/retroarch/userdata/system";
    const system_directory_subdirectory = system_directory + "/mkxp-z/RTP";
    fs.mkdirTree(system_directory_subdirectory);
    fs.rename(
      system_directory + "/RTP.mkxpz",
      system_directory_subdirectory + "/" + RTP_PATH.split("/").slice(-1)[0],
    );
  }

  // If RetroArch was not built with OPFS support but was built with IDBFS support,
  // persist saves and save states to IndexedDB so that the user doesn't lose all of their saves and save states whenever the page is reloaded or closed
  if (fs.filesystems?.IDBFS !== undefined) {
    fs.mkdirTree(SAVE_DIRECTORY);
    fs.mkdirTree(STATE_DIRECTORY);
    fs.mount(fs.filesystems.IDBFS, { autoPersist: true }, SAVE_DIRECTORY);
    fs.mount(fs.filesystems.IDBFS, { autoPersist: true }, STATE_DIRECTORY);
    await new Promise<void>((resolve, reject) => {
      fs.syncfs(true, (err: Error | null) => {
        if (err === null) {
          resolve();
        } else {
          reject(err);
        }
      });
    });
  }
}

bar.destroy();
status(null);
spinner.stop();

// RetroArch pide la pantalla completa para su lienzo (en el movil, al tocar): asi taparia los botones y el menu, que van encima; que sea
// la de toda la pagina
nostalgist.getCanvas().requestFullscreen = (options) =>
  document.documentElement.requestFullscreen(options);
// y al arrancar (su video no es a pantalla completa) la quita: que solo la quite el menu de los tres puntos (o Esc)
const exitFullscreen = document.exitFullscreen.bind(document);
document.exitFullscreen = () => Promise.resolve();

// Pokemon Metal Gear: el juego sabe si se juega con los botones tactiles (teclas.rb, MGKeys: los textos dicen "el boton A" y no "la tecla C").
// Ruby va aislado (no ve el entorno ni el resto de archivos): solo ve su carpeta de partidas, como /Save/ (la que monta mkxp-z con el
// titulo del juego), y ahi se deja el archivo "tactil"
if (opfs !== null) {
  try {
    let dir = opfs;
    for (const name of SAVE_DIRECTORY.slice(PERSISTENT_DIRECTORY.length + 1)
      .split("/")
      .concat(["mkxp-z", "mkxp-z", "Saves", "Pokemon Metal Gear-"])) {
      dir = await dir.getDirectoryHandle(name, { create: true });
    }
    if (touch) {
      await dir.getFileHandle("tactil", { create: true });
    } else {
      await dir.removeEntry("tactil").catch(() => {});
    }
  } catch (err) {
    console.error(err);
  }
}

// Pantalla completa (y apaisado en el movil); se pide al pulsar, que el navegador solo la deja tras un gesto
const fullscreen = () => {
  if (document.fullscreenElement !== null) return;
  document.documentElement
    .requestFullscreen({ navigationUI: "hide" })
    .then(() => {
      if (touch) {
        screen.orientation?.lock?.("landscape").catch(() => {});
      }
    })
    .catch(() => {});
};

// El juego empieza al pulsar el boton de jugar: asi el sonido puede sonar (el navegador lo exige) y se pone a pantalla completa
{
  const prompt = document.getElementById("user-activation-prompt");
  if (prompt !== null) {
    prompt.style.display = "initial";
  }
  await new Promise<void>((resolve) => {
    const events = ["keydown", "mouseup", "touchend"];
    const listener = (ev: Event) => {
      if (ev instanceof KeyboardEvent && ev.key === "Escape") return;
      for (const e of events) {
        document.body.removeEventListener(e, listener);
      }
      fullscreen();
      resolve();
    };
    for (const e of events) {
      document.body.addEventListener(e, listener);
    }
  });
  if (prompt !== null) {
    prompt.style.display = "none";
  }
}

// Los botones tactiles, como un mando (la posicion de cada boton es la de su centro): la cruceta y A (actuar), B (cancelar y agacharse), X (el menu) e Y (usar el objeto equipado),
// los del juego (teclas.rb); lo demas, en el menu de los tres puntos
const gamepadTarget = document.getElementById("gamepad-target");
if (touch && gamepadTarget !== null) {
  const press = (button: string) => (state: { isActive: boolean }) => {
    (state.isActive ? nostalgist.pressDown : nostalgist.pressUp).call(
      nostalgist,
      { button },
    );
  };
  // cada mando, en su cuadro de abajo a cada lado (index.html: #pad-izq, #pad-der)
  const left = document.createElement("div");
  const right = document.createElement("div");
  left.id = "pad-izq";
  right.id = "pad-der";
  gamepadTarget.append(left, right);
  const R = 24;
  const pad = (
    parentElement: HTMLElement,
    id: string,
    text: string,
    button: string,
    left: number,
    bottom: number,
  ) =>
    new Button({
      id,
      text,
      parentElement,
      radius: R,
      position: { left: left * R + "px", bottom: bottom * R + "px" },
      onInput: press(button),
    });
  new Gamepad([
    pad(left, "gamepad-up", "▲", "up", 3, 5),
    pad(left, "gamepad-down", "▼", "down", 3, 1),
    pad(left, "gamepad-left", "◀", "left", 1, 3),
    pad(left, "gamepad-right", "▶", "right", 5, 3),
    pad(right, "gamepad-x", "X", "x", 3, 5),
    pad(right, "gamepad-b", "B", "b", 3, 1),
    pad(right, "gamepad-y", "Y", "r3", 1, 3),
    pad(right, "gamepad-a", "A", "a", 5, 3),
  ]);
}

// El menu de los tres puntos: pantalla completa y lo del emulador (estados, avance rapido, camara lenta)
{
  const menuButton = document.getElementById("menu-button")!;
  const menu = document.getElementById("menu")!;
  menuButton.style.display = "block";
  const close = () => {
    menu.style.display = "none";
  };
  menuButton.addEventListener("click", (ev) => {
    ev.stopPropagation();
    menu.style.display = menu.style.display === "block" ? "none" : "block";
  });
  document.addEventListener("click", close);
  const actions: Record<string, () => void> = {
    fullscreen: () => {
      if (document.fullscreenElement !== null) {
        exitFullscreen().catch(() => {});
      } else {
        fullscreen();
      }
    },
    save: () => {
      // (`nostalgist.sendCommand("SAVE_STATE")` no siempre funciona)
      for (const type of ["keydown", "keyup"]) {
        nostalgist
          .getCanvas()
          .dispatchEvent(new KeyboardEvent(type, { code: "F2" }));
      }
    },
    load: () => nostalgist.sendCommand("LOAD_STATE"),
    fast: () => nostalgist.sendCommand("FAST_FORWARD"),
    slow: () => nostalgist.sendCommand("SLOWMOTION"),
    install: installApp,
    sound: () => {
      if (soundOn) {
        localStorage.removeItem("mg sonido");
      } else {
        localStorage.setItem("mg sonido", "1");
      }
      location.reload();
    },
  };
  const soundItem = menu.querySelector<HTMLElement>('[data-action="sound"]')!;
  if (isIOS) {
    soundItem.textContent = soundOn
      ? "Quitar el sonido (reinicia)"
      : "Probar el sonido (reinicia)";
    soundItem.style.display = "block";
  }
  for (const item of menu.querySelectorAll<HTMLElement>("[data-action]")) {
    item.addEventListener("click", () => {
      close();
      actions[item.dataset.action!]();
    });
  }
}

// "Cargando..." desde que se pulsa hasta que el juego pinta su primera imagen: entonces escribe "[MG] listo" (teclas.rb), que llega
// aqui por la consola, como todo lo que escribe el motor
status("Cargando…");
if (spinnerTarget !== null) {
  spinner.spin(spinnerTarget);
}
const consoleLog = console.log;
const consoleError = console.error;
const loaded = () => {
  status(null);
  spinner.stop();
  console.log = consoleLog;
  console.error = consoleError;
};
const watch =
  (orig: typeof console.log) =>
  (...args: unknown[]) => {
    orig(...args);
    if (args.some((a) => String(a).includes("[MG] listo"))) loaded();
  };
console.log = watch(consoleLog);
console.error = watch(consoleError);
// (por si no llega: con "Seguir sin actualizar", la version guardada del juego puede no escribirlo)
setTimeout(loaded, 30000);

await nostalgist.start();
if (logBox !== null) {
  setInterval(() => {
    logMem =
      "memoria del motor: " +
      wasmMemories
        .map((m) => Math.round(m.buffer.byteLength / 1048576) + " MB")
        .join(" + ");
    logShow();
  }, 1000);
}
