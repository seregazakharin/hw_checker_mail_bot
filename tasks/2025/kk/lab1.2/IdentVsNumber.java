import java.util.regex.Matcher;
import java.util.regex.Pattern;

// Компиляция для Windows:
// javac -encoding utf8 IdentVsNumber.java

public class IdentVsNumber
{
	public static void main(String args[])
	{
		test_match("Альфа123!");
		test_match("42 + 1");
		test_match("  Ой!  ");
	}

	public record Domain(String name, Pattern pattern) {};

	// Лексические домены
	static Domain[] DOMAINS = {
		new Domain("IDENT", Pattern.compile("\\A\\p{L}[\\p{L}0-9]*")),
		new Domain("NUMBER", Pattern.compile("\\A[0-9]+")),
	};

	public static void test_match(String text)
	{
		for (Domain d : DOMAINS) {
			Matcher m = d.pattern.matcher(text);
			if (m.find()) {
				System.out.println(d.name + ": " + m.group(0));
			} else {
				System.out.println("Домен " + d.name + " не найден");
			}
		}
	}
}
