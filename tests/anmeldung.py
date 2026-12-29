# Anmeldung für die Regeltests (29.12.2026)
# Liest E-Mail und Passwort des Admin-Kontos aus dem macOS-Schlüsselbund, Eintrag „lueckentext-regeltest“.
# Gibt es den Eintrag nicht, wird im Terminal gefragt. Nichts davon wird gespeichert oder ausgegeben.
# Eintrag einmalig anlegen (fragt das Passwort unsichtbar ab), E-Mail einsetzen:
#   security add-generic-password -U -s lueckentext-regeltest -a "E-MAIL" -w
# Eintrag löschen:
#   security delete-generic-password -s lueckentext-regeltest
import getpass, re, subprocess
EINTRAG = "lueckentext-regeltest"

def schluesselbund():
    def lesen(*zusatz):
        return subprocess.run(["security", "find-generic-password", "-s", EINTRAG, *zusatz], capture_output=True, text=True)
    try:
        angaben, passwort = lesen("-g"), lesen("-w")
    except FileNotFoundError:
        return None   # kein Mac
    konto = re.search(r'"acct"<blob>="([^"]+)"', angaben.stdout)
    if angaben.returncode or passwort.returncode or not konto: return None
    # Bei Umlauten und Sonderzeichen gibt macOS das Passwort als Hexadezimalzahl aus
    hexwert = re.search(r"^password: 0x([0-9A-Fa-f]+)", angaben.stderr, re.M)
    if hexwert: return konto.group(1), bytes.fromhex(hexwert.group(1)).decode("utf-8")
    return konto.group(1), passwort.stdout.rstrip("\n")

def zugang():
    z = schluesselbund()
    if z:
        print("Anmeldung aus dem Schlüsselbund: " + z[0])
        return z
    return input("E-Mail Admin-Konto: ").strip(), getpass.getpass("Passwort (unsichtbar): ")
