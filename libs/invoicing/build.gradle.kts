plugins {
    id("ledgerlite.kotlin-library")
}

dependencies {
    api(project(":libs:money"))
    api(project(":libs:posting"))
    api(project(":libs:tax"))
}
