import importlib
import importlib.util
import sys
import site
import os

# Try to find an installed 'qrcode' package outside the current project directory
spec = importlib.util.find_spec('qrcode')
# If the spec points to a local file in this project, search site-packages explicitly
def _is_local_origin(spec_origin: str) -> bool:
    if not spec_origin:
        return True
    # Normalize
    origin = os.path.abspath(spec_origin)
    return origin.startswith(os.path.abspath(os.path.dirname(__file__)))

if spec is None or _is_local_origin(spec.origin):
    found = False
    for p in site.getsitepackages() + [site.getusersitepackages()]:
        try:
            # Inspect the directory directly for qrcode module or package
            qrcode_py = os.path.join(p, 'qrcode.py')
            qrcode_pkg = os.path.join(p, 'qrcode')
            if os.path.isfile(qrcode_py):
                spec = importlib.util.spec_from_file_location('qrcode', qrcode_py)
                found = True
                break
            if os.path.isdir(qrcode_pkg):
                init_py = os.path.join(qrcode_pkg, '__init__.py')
                if os.path.isfile(init_py):
                    spec = importlib.util.spec_from_file_location('qrcode', init_py)
                    found = True
                    print('found candidate in site packages:', spec.origin)
                    break
        except Exception:
            continue
    if not found:
        pass
        # As a last resort, look through sys.meta_path loaders for a matching module
        pass

if spec is None or not spec.origin:
    raise ImportError("Le paquet 'qrcode' est introuvable. Installez-le avec: pip install qrcode pillow")

# If the found spec is inside site-packages, load it explicitly to avoid local shadowing
origin = os.path.abspath(spec.origin)
site_paths = [os.path.abspath(p) for p in site.getsitepackages() + [site.getusersitepackages()]]
if any(origin.startswith(p) for p in site_paths):
    module = importlib.util.module_from_spec(spec)
    # Make sure imports like 'from qrcode.constants import ...' work during exec
    previous = sys.modules.get('qrcode')
    sys.modules['qrcode'] = module
    try:
        spec.loader.exec_module(module)
    finally:
        # leave the loaded module in sys.modules (we want to use it)
        pass
    qrcode = module
else:
    # Fallback to normal import which may be the local module if nothing else found
    qrcode = importlib.import_module('qrcode')

def generate_qr_code(data, filename):
    # debug: qrcode module ready
    # Creating a QR code instance
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    # Adding data to the QR code
    qr.add_data(data)
    qr.make(fit=True)
    # Creating an image from the QR code
    qr_image = qr.make_image(fill_color="black", back_color="white")
    # Saving the image
    qr_image.save(filename)


# Example usage
if __name__ == "__main__":
    url = "https://github.com/EpitechMscProPromo2028/T-WEB-501-TLS_10"
    generate_qr_code(url, "qrcode.png")
