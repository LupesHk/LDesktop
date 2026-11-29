import json

from core.paths import DATA_DIR


SHORTCUT_SETTINGS_FILE = DATA_DIR / "shortcut_settings.json"

DEFAULT_SHORTCUTS = {
    "capture": "f8",
    "replay": "f9",
    "overlay": "alt+l",
}


def load_shortcuts():
    try:
        with SHORTCUT_SETTINGS_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, dict):
            data = {}
    except FileNotFoundError:
        data = {}
    except Exception as error:
        print(f"[SHORTCUTS] Erro ao ler configurações: {error}")
        data = {}

    settings = {
        key: str(data.get(key) or default).strip().lower()
        for key, default in DEFAULT_SHORTCUTS.items()
    }

    if not all(settings.values()) or len(set(settings.values())) != 3:
        print("[SHORTCUTS] Invalid settings; using defaults.")
        return DEFAULT_SHORTCUTS.copy()

    return settings


def save_shortcuts(capture, replay, overlay="alt+l"):
    settings = {
        "capture": str(capture).strip().lower(),
        "replay": str(replay).strip().lower(),
        "overlay": str(overlay).strip().lower(),
    }

    if not all(settings.values()):
        raise ValueError("Defina todos os atalhos.")

    if len(set(settings.values())) != 3:
        raise ValueError("Os atalhos precisam ser diferentes.")

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    temporary = SHORTCUT_SETTINGS_FILE.with_suffix(".json.tmp")
    with temporary.open("w", encoding="utf-8") as file:
        json.dump(settings, file, ensure_ascii=False, indent=4)

    temporary.replace(SHORTCUT_SETTINGS_FILE)
    print(f"[SHORTCUTS] Salvos: captura={capture}, replay={replay}")
    return settings
