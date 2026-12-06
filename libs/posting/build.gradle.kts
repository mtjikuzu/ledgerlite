plugins {
    id("ledgerlite.kotlin-library")
}

dependencies {
    api(project(":libs:money"))
    api(project(":libs:accounts"))
    api(project(":libs:journal"))
}
