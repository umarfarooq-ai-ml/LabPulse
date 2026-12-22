// Relay one request at a time so Streamlit reruns cannot coalesce button clicks.
const labRequest = (() => {
    const send = (type, data) => window.parent.postMessage(
        {isStreamlitMessage: true, type: "streamlit:" + type, ...data}, "*"
    );
    let current, queue = Promise.resolve();
    window.addEventListener("message", event => {
        if (event.source !== window.parent || event.data?.type !== "streamlit:render") return;
        const reply = event.data.args.reply;
        if (current && reply?.id === current.id) {
            clearTimeout(current.timeout);
            current.resolve(Response.json(reply.body, {status: reply.status}));
            current = null;
        }
    });
    send("componentReady", {apiVersion: 1});
    send("setFrameHeight", {height: 840});
    return (url, options = {}) => {
        const target = new URL(url, location.origin);
        const value = {id: crypto.randomUUID(), method: options.method || "GET",
            path: target.pathname + target.search, body: JSON.parse(options.body || "null")};
        const execute = () => new Promise((resolve, reject) => {
            const timeout = setTimeout(() => {
                current = null;
                reject(new Error("Connection timed out. Please refresh."));
            }, 20000);
            current = {id: value.id, resolve, timeout};
            send("setComponentValue", {value, dataType: "json"});
        });
        queue = queue.then(execute, execute);
        return queue;
    };
})();
