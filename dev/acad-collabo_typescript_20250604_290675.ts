// Whiteboard Service using Operational Transformation
class WhiteboardService {
  private operations: Map<string, OTDocument> = new Map();
  
  handleOperation(roomId: string, operation: IOperation) {
    const doc = this.operations.get(roomId) || new OTDocument();
    const transformed = doc.applyOperation(operation);
    this.broadcast(roomId, transformed);
  }

  private broadcast(roomId: string, op: IOperation) {
    io.to(roomId).emit('whiteboard-update', op);
  }
}

// WebRTC Signaling Server
io.on('connection', (socket) => {
  socket.on('join-room', (roomId, userId) => {
    socket.join(roomId);
    socket.to(roomId).emit('user-connected', userId);
    
    socket.on('disconnect', () => {
      socket.to(roomId).emit('user-disconnected', userId);
    });
  });
});