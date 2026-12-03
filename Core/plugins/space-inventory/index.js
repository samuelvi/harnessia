// OpenCode V2 local plugin. All displayed text comes from the prepared Space.
export default {
  id: "harnessia-space-inventory",
  async setup(ctx) {
    const { directory, notice } = ctx.options
    if (ctx.location.directory !== directory) return

    const controller = new AbortController()
    async function announce(sessionID) {
      // Creation and startup recovery may race. OpenCode deduplicates inbox IDs.
      try {
        await ctx.session.synthetic({
          sessionID,
          id: `msg_${sessionID.slice(4)}_inventory`,
          text: notice,
          description: notice,
          resume: false,
        })
      } catch (error) {
        if (!controller.signal.aborted) console.error("Harnessia session inventory:", error.message)
      }
    }
    const events = ctx.event.subscribe({ types: ["session.created"], signal: controller.signal })
    async function listen() {
      for await (const event of events) {
        const session = event.data
        if (session.parentID || session.location.directory !== directory) continue
        await announce(session.sessionID)
      }
    }
    void listen().catch((error) => {
      if (!controller.signal.aborted) console.error("Harnessia session inventory:", error.message)
    })
    // On cold opens the client can create the session before loading this plugin.
    // Recover only new, untouched root sessions in this exact Space.
    const since = Date.now() - 60_000
    void ctx.session.list({ directory, limit: 32 }).then(async (page) => {
      for (const session of page.data) {
        if (controller.signal.aborted) return
        if (session.location?.directory === directory && !session.parentID && !session.fork &&
            session.time.created >= since && session.time.created === session.time.updated) {
          await announce(session.id)
        }
      }
    }).catch((error) => {
      if (!controller.signal.aborted) console.error("Harnessia inventory startup:", error.message)
    })
    return () => controller.abort()
  },
}
