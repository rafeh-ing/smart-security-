from payload_engine.parser_manager import ParserManager

repositories = {
    "sqlmap": "/home/rafeh/tools/sqlmap"
}

manager = ParserManager(repositories)

df = manager.run()

print()
print(df.shape)
print(df.head())
