import com.sun.net.httpserver.HttpServer;
import com.sun.net.httpserver.HttpExchange;
import java.io.*;
import java.net.*;
import java.net.http.*;
import java.nio.file.*;

public class InnerForgeServer {
    private static final String FRONTEND_DIR = "../frontend";
    private static final String PYTHON_BASE = "http://127.0.0.1:5000";

    public static void main(String[] args) throws Exception {
        HttpServer server = HttpServer.create(new InetSocketAddress("0.0.0.0", 8080), 0);
        HttpClient client = HttpClient.newHttpClient();

        server.createContext("/api/", (HttpExchange ex) -> {
            String path = ex.getRequestURI().getRawPath();
            String query = ex.getRequestURI().getRawQuery();
            String target = PYTHON_BASE + path + (query != null ? "?" + query : "");
            String method = ex.getRequestMethod().toUpperCase();
            byte[] body = (method.equals("POST") || method.equals("PUT"))
                    ? ex.getRequestBody().readAllBytes() : null;
            proxy(ex, client, method, target, body);
        });

        server.createContext("/", (HttpExchange ex) -> {
            String path = ex.getRequestURI().getPath();
            if (path.equals("/") || path.equals("/search") || path.equals("/history") || path.equals("/report")) {
                path = "/index.html";
            }
            Path file = Paths.get(FRONTEND_DIR + path).normalize();
            if (Files.exists(file) && !Files.isDirectory(file)) {
                String mime = "text/html; charset=utf-8";
                if (path.endsWith(".css")) mime = "text/css; charset=utf-8";
                else if (path.endsWith(".js")) mime = "application/javascript; charset=utf-8";
                else if (path.endsWith(".json")) mime = "application/json; charset=utf-8";
                else if (path.endsWith(".svg")) mime = "image/svg+xml";
                else if (path.endsWith(".png")) mime = "image/png";
                else if (path.endsWith(".jpg") || path.endsWith(".jpeg")) mime = "image/jpeg";
                else if (path.endsWith(".webp")) mime = "image/webp";
                byte[] bytes = Files.readAllBytes(file);
                ex.getResponseHeaders().set("Content-Type", mime);
                ex.sendResponseHeaders(200, bytes.length);
                try (OutputStream os = ex.getResponseBody()) { os.write(bytes); }
            } else {
                ex.sendResponseHeaders(404, -1);
            }
        });

        System.out.println("InnerForge Java Server running on http://localhost:8080");
        server.start();
    }

    private static void proxy(HttpExchange ex, HttpClient client, String method, String url, byte[] body) throws IOException {
        try {
            HttpRequest.Builder b = HttpRequest.newBuilder().uri(URI.create(url));
            String devKey = ex.getRequestHeaders().getFirst("X-Dev-Key");
            if (devKey != null && !devKey.isEmpty()) b.header("X-Dev-Key", devKey);

            if (method.equals("POST")) b.header("Content-Type", "application/json").POST(HttpRequest.BodyPublishers.ofByteArray(body));
            else if (method.equals("PUT")) b.header("Content-Type", "application/json").PUT(HttpRequest.BodyPublishers.ofByteArray(body));
            else if (method.equals("DELETE")) b.DELETE();
            else b.GET();

            HttpResponse<byte[]> resp = client.send(b.build(), HttpResponse.BodyHandlers.ofByteArray());
            sendJson(ex, resp.statusCode(), resp.body());
        } catch (Exception e) {
            sendJson(ex, 500, "{\"error\":\"Backend service unavailable\"}".getBytes());
        }
    }

    private static void sendJson(HttpExchange ex, int status, byte[] body) throws IOException {
        ex.getResponseHeaders().set("Content-Type", "application/json; charset=utf-8");
        ex.getResponseHeaders().set("Access-Control-Allow-Origin", "*");
        ex.sendResponseHeaders(status, body.length);
        try (OutputStream os = ex.getResponseBody()) { os.write(body); }
    }
}