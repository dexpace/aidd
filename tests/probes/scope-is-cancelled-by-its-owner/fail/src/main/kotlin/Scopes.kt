val app = CoroutineScope(SupervisorJob())
val ui = MainScope()

fun start() {
    GlobalScope.launch { poll() }
}
