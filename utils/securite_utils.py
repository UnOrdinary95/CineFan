import os

from passlib.context import CryptContext

MOT_DE_PASSE_MAX_OCTETS = 72

contexte = CryptContext(schemes=["bcrypt"])


def hacher(mot_de_passe):
    return contexte.hash(mot_de_passe)


def verifier(mot_de_passe, hash_stocke):
    if len(mot_de_passe.encode()) > MOT_DE_PASSE_MAX_OCTETS:
        return False
    try:
        return contexte.verify(mot_de_passe, hash_stocke)
    except ValueError:
        return False


def pseudo_super_admin():
    return os.environ.get("SUPER_ADMIN_PSEUDO")


def est_super_admin(pseudo, mot_de_passe):
    pseudo_attendu = pseudo_super_admin()
    mot_de_passe_attendu = os.environ.get("SUPER_ADMIN_MOT_DE_PASSE")
    if not pseudo_attendu or not mot_de_passe_attendu:
        return False
    return pseudo == pseudo_attendu and mot_de_passe == mot_de_passe_attendu
