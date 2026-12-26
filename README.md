# CodeRipple

One small change can ripple through the whole code. CodeRipple shows where it goes and which tests to run.

It takes a code change in a Java project and shows what the change could break.

## Status
Early work. So far there is only the demo app that CodeRipple will analyse: a small shop that prices an order. The tool itself has not been built yet.

## Run the demo app's tests
You need Java 21 or newer, and Maven.

```bash
mvn -f demo-app/pom.xml test
```

The plan for the whole project is in [PROJECT_BRIEF.md](PROJECT_BRIEF.md).
