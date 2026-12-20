package com.example.foodapp.macrobenchmark

import androidx.benchmark.macro.CompilationMode
import androidx.benchmark.macro.BaselineProfileMode
import androidx.benchmark.macro.StartupMode
import androidx.benchmark.macro.StartupTimingMetric
import androidx.benchmark.macro.junit4.MacrobenchmarkRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.filters.LargeTest
import androidx.test.uiautomator.By
import androidx.test.uiautomator.Until
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import androidx.test.platform.app.InstrumentationRegistry
import android.os.Bundle
import android.content.ComponentName
import android.content.Intent

/** Logged-out startup. ReportDrawn in LoginScreen supplies TTFD on supported Android versions. */
@LargeTest
@RunWith(AndroidJUnit4::class)
class StartupBenchmark {
    @get:Rule
    val benchmarkRule = MacrobenchmarkRule()

    @Test
    fun coldStartupNoCompilation() = measureStartup(StartupMode.COLD, CompilationMode.None())

    @Test
    fun coldStartupWithBaselineProfile() = measureStartup(
        StartupMode.COLD,
        CompilationMode.Partial(baselineProfileMode = BaselineProfileMode.Require, warmupIterations = 0)
    )

    @Test
    fun warmStartupWithBaselineProfile() = measureStartup(
        StartupMode.WARM,
        CompilationMode.Partial(baselineProfileMode = BaselineProfileMode.Require, warmupIterations = 0)
    )

    private fun measureStartup(mode: StartupMode, compilation: CompilationMode) = benchmarkRule.measureRepeated(
        packageName = "com.example.jetpackcompose.benchmark",
        metrics = listOf(StartupTimingMetric()),
        compilationMode = compilation,
        startupMode = mode,
        iterations = InstrumentationRegistry.getArguments().getString("iterations")?.toInt() ?: 10,
        setupBlock = {
            diagnosticStage("before pressHome")
            pressHome()
            diagnosticStage("after pressHome")
        }
    ) {
        diagnosticStage("before startActivityAndWait")
        if (InstrumentationRegistry.getArguments().getString("explicitComponentLaunch") == "true") {
            // Some OEM builds never close UiAutomation's `am start -W` output pipe.
            // Use the Android API for the same Activity inside the measured trace.
            assertTrue(
                "Target process was already alive before launch",
                device.executeShellCommand("pidof com.example.jetpackcompose.benchmark").trim().isEmpty()
            )
            val instrumentation = InstrumentationRegistry.getInstrumentation()
            instrumentation.uiAutomation.adoptShellPermissionIdentity(
                "android.permission.START_ACTIVITIES_FROM_BACKGROUND"
            )
            try {
                instrumentation.context.startActivity(
                Intent(Intent.ACTION_MAIN).apply {
                    component = ComponentName(
                        "com.example.jetpackcompose.benchmark", "com.example.jetpackcompose.MainActivity"
                    )
                    addCategory(Intent.CATEGORY_LAUNCHER)
                    flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK
                }
                )
            } finally {
                instrumentation.uiAutomation.dropShellPermissionIdentity()
            }
        } else {
            startActivityAndWait()
        }
        diagnosticStage("after startActivityAndWait; before login check")
        assertTrue(
            "Expected logged-out login screen. Clear only the benchmark app data before retrying.",
            device.wait(Until.hasObject(By.text("Đăng nhập để tiếp tục")), 10_000)
        )
        diagnosticStage("after login check")
        if (InstrumentationRegistry.getArguments().getString("explicitComponentLaunch") == "true") {
            // Leave the trace open for ReportDrawn's frame after the UI assertion.
            Thread.sleep(1_000)
        }
    }

    private fun diagnosticStage(message: String) {
        if (InstrumentationRegistry.getArguments().getString("startupDiagnostics") == "true") {
            InstrumentationRegistry.getInstrumentation().sendStatus(
                2, Bundle().apply { putString("stream", "Startup diagnostic: $message\n") }
            )
        }
    }
}
