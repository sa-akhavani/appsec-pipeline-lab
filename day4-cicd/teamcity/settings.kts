// The same security stage as .github/workflows/security.yml, expressed as TeamCity Kotlin DSL
// (versioned settings, stored in .teamcity/settings.kts). Illustrative: not run against a server.
//
// Concept map:  GitHub Actions          TeamCity
//               workflow / job          project / build configuration
//               runner                  build agent (pools, agent requirements)
//               secret                  password parameter (stored as credentialsJSON:<id> in VCS)
//               reusable workflow       template, or a shared Kotlin function / meta-runner
//               job summary, annotations  service messages, build problems, custom statistics
//               pull_request trigger    VCS trigger + Pull Requests build feature; Perforce Shelve Trigger
import jetbrains.buildServer.configs.kotlin.*
import jetbrains.buildServer.configs.kotlin.buildFeatures.commitStatusPublisher
import jetbrains.buildServer.configs.kotlin.buildSteps.script
import jetbrains.buildServer.configs.kotlin.triggers.vcs

version = "2025.03"

project {
    buildType(SecurityChecks)
    params {
        // The value lives in TeamCity's credential store; the DSL only references it.
        password("env.REGISTRY_TOKEN", "credentialsJSON:00000000-0000-0000-0000-000000000000", display = ParameterDisplay.HIDDEN)
        param("env.GATE_MODE", "monitor")
    }
}

// One reusable function = one paved-road security step every project can call.
fun BuildSteps.semgrepScan(rulesDir: String, target: String) {
    script {
        name = "Semgrep ($target)"
        dockerImage = "semgrep/semgrep"   // pin by digest in real use
        scriptContent = """
            set -eu
            start=${'$'}(date +%s)
            semgrep scan --metrics=off --config $rulesDir --sarif -o semgrep.sarif $target || true
            n=${'$'}(python3 -c "import json;print(sum(len(r['results']) for r in json.load(open('semgrep.sarif'))['runs']))")
            # Custom statistics show up as charts on the build configuration: trends for free.
            echo "##teamcity[buildStatisticValue key='security.semgrep.findings' value='${'$'}n']"
            echo "##teamcity[buildStatisticValue key='security.semgrep.seconds' value='${'$'}(( ${'$'}(date +%s) - start ))']"
            if [ "${'$'}GATE_MODE" = "enforce" ] && [ "${'$'}n" -gt 0 ]; then
              echo "##teamcity[buildProblem description='Semgrep found ${'$'}n issue(s)' identity='semgrep-findings']"
            fi
        """.trimIndent()
    }
}

object SecurityChecks : BuildType({
    name = "Security checks"
    artifactRules = "*.sarif => security-reports"

    vcs {
        root(DslContext.settingsRoot)
        cleanCheckout = true
    }

    steps {
        semgrepScan(".semgrep", "app")
    }

    triggers {
        vcs { }   // for Perforce pre-submit checks, add a "Perforce Shelve Trigger" on this configuration
    }

    features {
        commitStatusPublisher {
            publisher = github {
                githubUrl = "https://api.github.com"
                authType = vcsRoot()
            }
        }
    }

    requirements {
        // Agent pools are assigned per project; requirements then filter agents inside the pool.
        // Keep scans that run third-party tools off agents that hold release signing material.
        doesNotContain("teamcity.agent.name", "signing")
    }

    failureConditions {
        executionTimeoutMin = 20
    }
})
