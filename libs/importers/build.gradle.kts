plugins {
    id("ledgerlite.kotlin-library")
}

dependencies {
    api(project(":libs:money"))
    api(project(":libs:journal"))
    api(project(":libs:accounts"))
}
