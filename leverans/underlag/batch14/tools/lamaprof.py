import torch, time, numpy as np, sys
torch.set_num_threads(int(sys.argv[1]))
m = torch.jit.load('/tmp/claude-0/s/088234394265/scratchpad/lama_model/big-lama.pt', map_location='cpu').eval()
for hw in [(96, 280), (184, 560), (200, 360)]:
    x = torch.rand(1, 3, *hw); k = torch.zeros(1, 1, *hw); k[..., 20:-20, 40:-40] = 1
    with torch.no_grad():
        m(x, k); t = time.time()
        for _ in range(3): m(x, k)
    print(hw, round((time.time() - t) / 3, 3), 's')
