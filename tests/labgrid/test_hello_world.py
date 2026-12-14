from labgrid.protocol import ConsoleProtocol


def test_hello_world_after_reset(target, reset_board):
    console = target.get_driver(ConsoleProtocol)
    reset_board()
    for i in range(1, 4):
        console.expect(rf"Hello, World! \(#{i}\)", timeout=15)
