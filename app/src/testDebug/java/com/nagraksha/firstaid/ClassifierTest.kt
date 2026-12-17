package com.nagraksha.firstaid

import com.nagraksha.firstaid.ml.SnakeClassifier
import org.junit.Assert.*
import org.junit.Test

class ClassifierTest {
    @Test fun redPixelUsesChannelSpecificNormalization() {
        val rgb = SnakeClassifier.normalize(intArrayOf(0xffff0000.toInt()))
        assertArrayEquals(floatArrayOf(2.2489083f, -2.0357143f, -1.8044444f), rgb, 1e-5f)
    }

    @Test fun rejectedPredictionIsDistinctFromNegativeClass() {
        val scores = FloatArray(7).apply { this[6] = 3f }
        assertEquals("unsure", SnakeClassifier.decide(scores, 2f, .5f))
        assertEquals("not_a_snake", SnakeClassifier.decide(scores, 1f, .5f))
    }
}
