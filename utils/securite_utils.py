from passlib.context import CryptContext

MOT_DE_PASSE_MAX_OCTETS = 72

contexte = CryptContext(schemes=["bcrypt"])


def hacher(mot_de_passe):
    return contexte.hash(mot_de_passe)


def verifier(mot_de_passe, hash_stocke):
    if len(mot_de_passe.encode()) > MOT_DE_PASSE_MAX_OCTETS:
        return False
    return contexte.verify(mot_de_passe, hash_stocke)
