export function connectNotifications(token, onMessage) {
    if (!token) {
        throw new Error("JWT access token is required.");
    }

    const protocol =
        window.location.protocol === "https:" ? "wss:" : "ws:";

    const wsUrl = new URL(
        `${protocol}//${window.location.host}/ws/notifications/`
    );

    wsUrl.searchParams.set("token", token);

    const socket = new WebSocket(wsUrl);

    socket.onopen = () => {
        console.log("WebSocket connected");
    };

    socket.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            onMessage(data);
        } catch (error) {
            console.error("Invalid WebSocket message:", error);
        }
    };

    socket.onclose = (event) => {
        console.log("WebSocket disconnected:", event.code);
    };

    socket.onerror = (error) => {
        console.error("WebSocket error:", error);
    };

    return socket;
}