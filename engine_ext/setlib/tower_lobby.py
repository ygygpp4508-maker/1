"""tower_lobby: 벨로라 타워 1층 로비 (server_room.py 의 lobby 버전). 룩: server."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sv_base", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                      "server_room.py"))
_sv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_sv)


def build(rng, lk):
    _sv.build(rng, lk, lobby=True)
