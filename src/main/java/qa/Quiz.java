package qa;

public final class Quiz {

    private Quiz(){}

    public static boolean passed(int score) {

        if (score < 0 || score > 100){
            throw new IllegalArgumentException("Expedted a percentage from 0 to 100");
        }

        return score >= 80;
    }
}