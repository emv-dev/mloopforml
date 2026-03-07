# mloopforml

Neural network surrogate hyperparameter optimization via a simple decorator.

```python
import mloopforml as mloop

params = {
    'lr': (1e-4, 1e-1),
    'batch_size': (16, 256),
    'dropout': (0.0, 0.5),
}

@mloop.optimize(params=params, steps=30, direction='maximize')
def objective(params):
    return train_model(**params)

if __name__ == '__main__':
    result = objective()
    print(result.best_params)
    print(result.best_score)
```

## Install

```bash
pip install mloopforml
```

## Requirements

- Python >=3.11
- numpy >=2.0
- scipy >=1.15
