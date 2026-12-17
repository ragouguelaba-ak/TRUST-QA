package qa;

import com.sun.net.httpserver.HttpServer;

import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import java.beans.Transient;
import java.io.IOException;
import java.lang.annotation.Target;

import static io.restassured.RestAssured.given;
import static io.restassured.http.ContentType.JSON;
import static org.hamcrest.Matchers.equalTo;

class QuizApiTest {

    private static HttpServer server;
    private static String url;

    //Start the server before executing all tests
    @BeforeAll
    static void start() throws IOException {
        server = QuizServer.start();
        url = "http://127.0.0.1:" + server.getAddress().getPort();
        System.out.println("Server started at: " + url);
    }

    //Stop the server after executing all tests
    @AfterAll
    static void stop(){
        if(server != null){
            server.stop(0);
        }
    }

    //Test 1: Valid quiz scores
    @ParameterizedTest
    @CsvSource({
        "79, false",
        "80, true",
        "100, true"
    })
    void returnsGrade(int score, boolean expected){
        given().baseUri(url)
        .when().get("/quiz/{score}", score)
        .then().statusCode(200).contentType(JSON)
        .body("score", equalTo(score))
        .body("passed", equalTo(expected));
    }

    //Test 2: Invalid quiz scores
    @ParameterizedTest
    @ValueSource(strings = {
        "-1",
        "101",
        "abc",
        "80.5"
    })
    void rejectsInvalidInput(String input){
        given().baseUri(url)
        .when().get("/quiz/{score}", input)
        .then().statusCode(400).contentType(JSON)
        .body("error", equalTo("invalid_score"));
    }

    //Test 3: Unsupported HTTP method
    @Test
    void rejectsPost(){
        given().baseUri(url)
        .when().post("/quiz/80")
        .then().statusCode(405).header("Allow", "GET").body("error", equalTo("method_not_allowed"));
    }

    //Test 4: Unknown endpoint
    @Test
    void rejectsUnknownRoute(){

        given().baseUri(url)
        .when().get("/missing")
        .then().statusCode(404).body("error", equalTo("not_found"));
    }
}