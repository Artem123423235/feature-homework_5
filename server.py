import http.server
import urllib.parse
import os

PORT = 8000

class MyHandler(http.server.BaseHTTPRequestHandler):
    # Обработка GET-запросов
    def do_GET(self):
        # Если запрос корневой — отдаём contacts.html
        if self.path == '/':
            self.path = '/contacts.html'

        # Защита от path traversal
        file_path = self.path.lstrip('/')
        if '..' in file_path or file_path.startswith('/'):
            self.send_error(404)
            return

        try:
            # Чтение файла с помощью контекстного менеджера
            with open(file_path, 'rb') as f:
                content = f.read()

            # Определение Content-Type
            if file_path.endswith('.html'):
                content_type = 'text/html'
            elif file_path.endswith('.css'):
                content_type = 'text/css'
            else:
                content_type = 'application/octet-stream'

            self.send_response(200)
            self.send_header('Content-type', content_type)
            self.end_headers()
            self.wfile.write(content)

        except FileNotFoundError:
            # Возвращаем 404 страницу
            try:
                with open('404.html', 'rb') as f:
                    content = f.read()
            except:
                content = b'<h1>404 Not Found</h1>'
            self.send_response(404)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(content)

        except Exception:
            # Внутренняя ошибка сервера — возвращаем 500
            try:
                with open('500.html', 'rb') as f:
                    content = f.read()
            except:
                content = b'<h1>500 Internal Server Error</h1>'
            self.send_response(500)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(content)

    # Обработка POST-запросов
    def do_POST(self):
        # Читаем тело запроса
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)

        # Парсим как форму
        try:
            parsed = urllib.parse.parse_qs(post_data.decode('utf-8'))
            print("=== POST-данные получены ===")
            for key, values in parsed.items():
                print(f"{key}: {', '.join(values)}")
        except:
            print("Raw POST data:", post_data)

        # Отвечаем той же страницей контактов
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        with open('contacts.html', 'rb') as f:
            self.wfile.write(f.read())

if __name__ == '__main__':
    server = http.server.HTTPServer(('', PORT), MyHandler)
    print(f"Сервер запущен на http://localhost:{PORT}")
    server.serve_forever()
