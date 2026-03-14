import os
import sys
import configparser
from PIL import Image

DEFAULT_OUTPUT_DIR_NAME = "_JPG"
DEFAULT_JPEG_QUALITY = 95
CFG_FILENAME = "config.cfg"


def is_webp(filepath: str) -> bool:
    """
    WebP magic bytes:
    RIFF....WEBP
    """
    try:
        with open(filepath, "rb") as f:
            header = f.read(12)
            return header[:4] == b"RIFF" and header[8:12] == b"WEBP"
    except Exception:
        return False


def load_config(script_dir: str) -> tuple[str, int]:
    """
    Beolvassa a config.cfg-t a script mappájából.
    Visszaadja: (output_dir_name, jpeg_quality)
    """
    cfg_path = os.path.join(script_dir, CFG_FILENAME)

    output_dir_name = DEFAULT_OUTPUT_DIR_NAME
    jpeg_quality = DEFAULT_JPEG_QUALITY

    if not os.path.exists(cfg_path):
        print(f"ℹ Nem találom a {CFG_FILENAME}-t, alapértékekkel futok.")
        return output_dir_name, jpeg_quality

    config = configparser.ConfigParser()
    try:
        config.read(cfg_path, encoding="utf-8")
    except Exception as e:
        print(f"⚠ Nem tudtam beolvasni a configot ({CFG_FILENAME}): {e}")
        print("ℹ Alapértékekkel futok.")
        return output_dir_name, jpeg_quality

    # output_dir_name
    try:
        raw_name = config.get("settings", "output_dir_name", fallback=DEFAULT_OUTPUT_DIR_NAME)
        raw_name = (raw_name or "").strip()
        if raw_name:
            output_dir_name = raw_name
        else:
            print(f"⚠ output_dir_name üres → visszaállok: {DEFAULT_OUTPUT_DIR_NAME}")
            output_dir_name = DEFAULT_OUTPUT_DIR_NAME
    except Exception:
        output_dir_name = DEFAULT_OUTPUT_DIR_NAME

    # jpeg_quality
    try:
        raw_q = config.get("settings", "jpeg_quality", fallback=str(DEFAULT_JPEG_QUALITY)).strip()
        q = int(raw_q)
        if q < 1 or q > 95:
            print("⚠ jpeg_quality kívül esik 1..95 tartományon → visszaállok 95-re.")
            jpeg_quality = DEFAULT_JPEG_QUALITY
        else:
            jpeg_quality = q
    except Exception:
        print("⚠ jpeg_quality nem szám → visszaállok 95-re.")
        jpeg_quality = DEFAULT_JPEG_QUALITY

    return output_dir_name, jpeg_quality


def process_directory(current_dir: str, output_dir_name: str, jpeg_quality: int) -> int:
    """
    Egyetlen könyvtár feldolgozása.
    Visszatér: konvertált fájlok száma ebben a könyvtárban
    """
    converted_here = 0
    output_dir = os.path.join(current_dir, output_dir_name)
    output_dir_created = False

    for filename in os.listdir(current_dir):
        input_path = os.path.join(current_dir, filename)

        if not os.path.isfile(input_path):
            continue

        if not is_webp(input_path):
            continue

        try:
            with Image.open(input_path) as img:
                img = img.convert("RGB")  # JPG-hez kell

                name, _ = os.path.splitext(filename)
                output_path = os.path.join(output_dir, f"{name}.jpg")

                if not output_dir_created and not os.path.exists(output_dir):
                    os.makedirs(output_dir, exist_ok=True)
                    output_dir_created = True

                img.save(output_path, "JPEG", quality=jpeg_quality)

            converted_here += 1
            print(f"✔ {current_dir} → {filename} (quality={jpeg_quality})")

        except Exception as e:
            print(f"✖ Hiba: {input_path} → {e}")

    return converted_here


def convert_recursive(root_dir: str, output_dir_name: str, jpeg_quality: int) -> None:
    total_converted = 0

    for current_dir, subdirs, _ in os.walk(root_dir):
        # Ne menjünk bele a kimeneti mappákba (bármilyen névre is van paraméterezve)
        subdirs[:] = [d for d in subdirs if d != output_dir_name]

        total_converted += process_directory(current_dir, output_dir_name, jpeg_quality)

    print("\n--- Összegzés ---")
    print(f"Kimeneti mappa neve: {output_dir_name}")
    print(f"JPG quality: {jpeg_quality}")
    print(f"Összes konvertált fájl: {total_converted}")


if __name__ == "__main__":
    # bemeneti mappa
    if len(sys.argv) >= 2:
        input_dir = sys.argv[1].strip().strip('"')
    else:
        input_dir = input("Add meg a könyvtár elérési útját: ").strip().strip('"')

    if not os.path.isdir(input_dir):
        print("❌ Hibás könyvtár!")
        raise SystemExit(1)

    # config a script helyéről
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir_name, jpeg_quality = load_config(script_dir)

    convert_recursive(input_dir, output_dir_name, jpeg_quality)
