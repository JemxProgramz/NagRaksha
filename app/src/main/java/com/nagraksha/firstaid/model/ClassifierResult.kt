package com.nagraksha.firstaid.model

/**
 * Result from the snake classifier.
 * Never lowers urgency - only adds information.
 */
data class ClassifierResult(
    val label: String,           // e.g., "cobra_type", "not_a_snake"
    val confidence: Float,       // 0.0 - 1.0
    val isVenomous: Boolean,     // true for all except "not_a_snake"
    val allScores: Map<String, Float> = emptyMap()
) {
    /** Human-readable group name */
    val displayName: String
        get() = when (label) {
            "cobra_type" -> "Cobra-type"
            "krait_type" -> "Krait-type"
            "russells_viper" -> "Russell's Viper"
            "saw_scaled_viper" -> "Saw-scaled Viper"
            "pit_viper" -> "Pit Viper"
            "other_venomous" -> "Other Venomous"
            "not_a_snake" -> "Not a Snake"
            else -> label
        }
    
    /** Safety badge text */
    val safetyBadge: String
        get() = if (isVenomous) "⚠ VENOMOUS GROUP" else "✓ Not a snake"
}

/**
 * Dummy classifier for Week 3 - returns fixed results for testing photo flow.
 */
object DummyClassifier {
    private val results = listOf(
        ClassifierResult("cobra_type", 0.87f, true),
        ClassifierResult("krait_type", 0.72f, true),
        ClassifierResult("russells_viper", 0.91f, true),
        ClassifierResult("saw_scaled_viper", 0.65f, true),
        ClassifierResult("pit_viper", 0.78f, true),
        ClassifierResult("other_venomous", 0.54f, true),
        ClassifierResult("not_a_snake", 0.95f, false)
    )
    private var index = 0
    
    fun classify(): ClassifierResult {
        val result = results[index % results.size]
        index++
        return result
    }
    
    fun reset() { index = 0 }
}