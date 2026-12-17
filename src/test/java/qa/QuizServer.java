package qa;

import com.sun.net.httpserver.HttpServer;

import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;

final class QuizServer {

    static HttpServer start() throws IOException {

        //Create a local HTTP server with a dynamic port
        var server = HttpServer.create(
            new InetSocketAddress("127.0.0.1", 0),
            0
        );

        //Register HTTP request handler
        server.createContext("/", exchange -> {
            String  path = exchange.getRequestURI().getPath();

            int status;
            String body;

            //Check whether the endpoint exists
            if (!path.startsWith("/quiz/") || path.substring(6).contains("/")){

                status = 404;
                body = "{\"error\":\"not_found\"}";
            }

            //Allow only GET requests
            else if(!exchange.getRequestMethod().equals("GET")){

                status = 405;
                exchange.getResponseHeaders().set("Allow", "GET");
                body = "{\"error\":\"method_not_allowed\"}";
            }

            //process the quiz score
            else {
                try{

                    int score = Integer.parseInt(path.substring(6));
                    boolean passed = Quiz.passed(score);
                    status = 200;
                    body = "{\"score\":" + score + ",\"passed\":" + passed + "}";

                }catch (IllegalArgumentException invalid){

                    status = 400;
                    body = "{\"error\":\"invalid_score\"}";
                }
            }
            
            //Convert response into UTF-8 bytes
            byte[] bytes = body.getBytes(StandardCharsets.UTF_8);

            //Configure response headers
            exchange.getResponseHeaders().set("Content-Type", "application/json");

            //Send HTTP status and response length
            exchange.sendResponseHeaders(status, bytes.length);

            //Write response body
            try(var out = exchange.getResponseBody()){
                out.write(bytes);
            }

        });

        //Start the HTTP Server
        server.start();

        return server;
    }
}