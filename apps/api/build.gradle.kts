plugins {
    id("ledgerlite.kotlin-library")
    alias(libs.plugins.kotlin.spring)
    alias(libs.plugins.spring.boot)
}

dependencies {
    implementation(platform(libs.spring.boot.bom))
    implementation(libs.spring.boot.starter.web)
    implementation(libs.jackson.kotlin)
    implementation(kotlin("reflect"))
    implementation(project(":libs:money"))
    implementation(project(":libs:ledger-core"))
    implementation(project(":libs:accounts"))
    implementation(project(":libs:journal"))
    implementation(project(":libs:posting"))
    implementation(project(":libs:tax"))
    implementation(project(":libs:invoicing"))
    implementation(project(":libs:payments"))
    implementation(project(":libs:reconciliation"))
    implementation(project(":libs:reporting"))
    implementation(project(":libs:audit"))
    implementation(project(":libs:importers"))
}
