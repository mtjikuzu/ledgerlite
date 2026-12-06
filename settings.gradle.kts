pluginManagement {
    includeBuild("build-logic")
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

dependencyResolutionManagement {
    repositories {
        mavenCentral()
    }
}

rootProject.name = "ledgerlite"

listOf(
    "money", "ledger-core", "accounts", "journal", "posting", "tax",
    "invoicing", "payments", "reconciliation", "reporting", "audit", "importers",
).forEach { include(":libs:$it") }

include(":apps:api")
