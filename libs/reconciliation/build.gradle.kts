plugins {
    id("ledgerlite.kotlin-library")
}

dependencies {
    api(project(":libs:money"))
    api(project(":libs:payments"))
    api(project(":libs:invoicing"))
}
