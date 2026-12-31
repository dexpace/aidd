suspend fun both() = coroutineScope {
    launch { poll() }
}

suspend fun each() = supervisorScope { launch { poll() } }

fun CoroutineScope.poller() = launch { poll() }
