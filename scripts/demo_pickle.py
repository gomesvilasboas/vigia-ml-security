"""Material didático: desserialização insegura. Um payload real seria o risco ML06."""

import pickle
import tempfile
from pathlib import Path


class MensagemInerte:
    """Objeto cuja reconstrução apenas imprime uma mensagem."""

    def __reduce__(self):
        return print, ("Mensagem inerte executada durante a desserialização.",)


def main() -> None:
    """Mostra uma desserialização inerte em arquivo temporário."""
    print("O arquivo de demonstração foi criado pelo próprio script em pasta temporária.")
    with tempfile.TemporaryDirectory() as pasta:
        caminho = Path(pasta) / "mensagem.pkl"
        try:
            caminho.write_bytes(pickle.dumps(MensagemInerte()))
            print("Agora o arquivo será carregado; observe a mensagem intermediária.")
            pickle.loads(caminho.read_bytes())
        finally:
            caminho.unlink(missing_ok=True)
    print("A mensagem apareceu como efeito da desserialização, sem outra ação.")
    print("Mitigações: origem confiável com hash; formatos só de pesos; weights_only=True.")


if __name__ == "__main__":
    main()
