from payload_engine.dataset.builder import DatasetBuilder

REPOSITORIES = {

    "sqlmap":
        "/home/rafeh/tools/sqlmap",

    "payloadsallthethings":
        "/home/rafeh/smart-security-dataset/notebooks/PayloadsAllTheThings",

    "hacktricks":
        "/home/rafeh/smart-security-dataset/payload_engine/raw/hacktricks",

    "nuclei":
        "/home/rafeh/smart-security-dataset/payload_engine/raw/nuclei",


    "seclists":
    "/home/rafeh/smart-security-dataset/tools/SecLists",



    "dalfox":
    "/home/rafeh/smart-security-dataset/payload_engine/raw/dalfox",

    "nosqlmap":
    "/home/rafeh/smart-security-dataset/payload_engine/raw/nosqlmap",

    "commix":
    "/home/rafeh/smart-security-dataset/payload_engine/raw/commix",


    "xsstrike":
    "/home/rafeh/smart-security-dataset/payload_engine/raw/xsstrike",
}

builder = DatasetBuilder(REPOSITORIES)

df = builder.build()

print("\nFinal shape:", df.shape)

print("\nAttack family distribution:\n")

print(df["attack_family"].value_counts().head(10))
