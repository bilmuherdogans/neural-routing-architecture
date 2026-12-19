"""Real image -> ResNet -> HTTP learning, with all writes in a temporary folder."""
import base64
import importlib
import json
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from unittest.mock import patch

from eye_core import GozBrain
from test_learning import Calibration


class ImageApiTests(unittest.TestCase):
    @unittest.skipUnless((Path(__file__).parent / 'test_data' / 'phone.jpg').exists(),
                         'test_data/phone.jpg is a private camera photo and is not distributed; '
                         'put any JPEG of a single object there to run this test')
    def test_image_learning_restart_and_validation(self):
        brain = GozBrain(64, Calibration().calib_id)
        brain.thumb_store = None
        # Import without loading or migrating the user's state.
        with patch.object(GozBrain, 'load', return_value=brain):
            server = importlib.import_module('eye_server')
        original_save = GozBrain.save
        with tempfile.TemporaryDirectory() as tmp:
            state = str(Path(tmp) / 'state.pkl')
            with (patch.object(server, 'brain', brain),
                  patch.object(server, 'STATE_FILE', state),
                  patch.object(server, 'SAMPLES_BIN', str(Path(tmp) / 'samples.f32')),
                  patch.object(server, 'SAMPLES_IDX', str(Path(tmp) / 'samples.jsonl')),
                  patch.object(GozBrain, 'save', autospec=True,
                               side_effect=lambda obj: original_save(obj, state))):
                http = ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
                host = f'127.0.0.1:{http.server_port}'
                thread = threading.Thread(target=http.serve_forever, daemon=True)
                thread.start()
                try:
                    with (patch.object(server, 'ALLOWED_HOSTS', {host}),
                          patch.object(server, 'ALLOWED_ORIGINS', {'http://' + host}),
                          patch.dict('os.environ', {'NRA_LOG_SAMPLES': '1'})):
                        def request(path, body=None):
                            data = None if body is None else json.dumps(body).encode()
                            req = urllib.request.Request('http://' + host + path, data=data,
                                                         headers={'Content-Type': 'application/json', 'Origin': 'http://' + host})
                            with urllib.request.urlopen(req, timeout=30) as response:
                                return json.load(response)

                        image = base64.b64encode((Path(__file__).parent / 'test_data' / 'phone.jpg').read_bytes()).decode()
                        payload = 'data:image/jpeg;base64,' + image
                        for _ in range(3):
                            result = request('/api/observe', {'image': payload, 'name': 'telefon'})
                            self.assertTrue(result['ok'])
                        self.assertEqual(result['tone'], 'known')
                        self.assertEqual(result['object_label'], 'telefon')
                        server.brain = GozBrain.load(state)
                        self.assertEqual(request('/api/status')['objects'][0]['samples'], 3)
                        result = request('/api/recognize', {'image': payload, 'live': True})
                        self.assertEqual(result['tone'], 'known')
                        self.assertEqual(request('/api/status')['encounters'], 3)
                        request('/api/object_name', {'object': result['best'], 'name': 'cep telefonu'})
                        self.assertEqual(request('/api/recognize', {'image': payload, 'live': True})['object_label'], 'cep telefonu')
                        with self.assertRaises(urllib.error.HTTPError) as error:
                            request('/api/observe', {'image': 'broken'})
                        self.assertEqual(error.exception.code, 400)
                        error.exception.close()
                        self.assertEqual(request('/api/status')['encounters'], 3)
                        self.assertEqual(len(Path(server.SAMPLES_IDX).read_text().splitlines()), 3)
                finally:
                    http.shutdown()
                    http.server_close()
                    thread.join(timeout=5)


if __name__ == '__main__':
    unittest.main()
