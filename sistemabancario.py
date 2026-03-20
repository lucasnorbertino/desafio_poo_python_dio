from datetime import date, datetime
from abc import ABC, abstractmethod, abstractproperty


class Conta:
    _saldo: float
    _numero: int
    _agencia: str
    
    def __init__(self, numero, agencia, cliente):
        self._saldo = 0
        self._numero = numero
        self._agencia = agencia
        self._cliente = cliente
        self._historico = Historico()

    @classmethod
    def nova_conta(cls, numero, agencia, cliente):
        return cls(numero, agencia, cliente)

    @property
    def saldo(self):
        return self._saldo
    
    @property
    def numero(self):
        return self._numero
    
    @property
    def agencia(self):
        return self._agencia
    
    @property
    def cliente(self):
        return self._cliente
    
    @property
    def historico(self):
        return self._historico

    def sacar(self, valor: float):
        saldo = self.saldo
        if valor > saldo:
            print("Operação não realizada, saldo insuficiente. Tente novamente.")
        elif valor > 0:
            self._saldo -= valor
            print(f"Saque realizado com sucesso.")
            return True
        else:
            print("Operação não realizada, o valor informado é inválido. Tente novamente.")
        return False

    def depositar(self, valor: float):
        if valor > 0:
            self._saldo += valor
            print(f"Depósito realizado com sucesso.")
        else:
            print("Operação não realizada, o valor informado é inválido. Tente novamente.")
            return False
        return True
    
    def __str__(self):
        return f"Agência: {self.agencia}, Número: {self.numero}, Cliente: {self.cliente}"


class ContaCorrente(Conta):
    limite: float
    limite_saques: int
    
    def __init__(self, numero, cliente, limite=500, limite_saques=3):
        super().__init__(numero, cliente)
        self.limite = limite
        self.limite_saques = limite_saques

    def sacar(self, valor):
        numero_saques = len(
            [transacao for transacao in self.historico.transacoes if transacao["tipo"] == Saque.__name__]
        )

        excedeu_limite = valor > self.limite
        exceder_saques = numero_saques >= self.limite_saques

        if excedeu_limite:
            print("Operação não realizada, o valor do saque excede o limite.")
        elif exceder_saques:
            print("Operação não realizada, o número de saques foi ultrapassado.")
        else:
            return super().sacar(valor)
        return False
    
    def __str__(self):
        return f"""
            Agência:\t{self.agencia}
            CC:\t\t{self.numero}
            Titular:\t{self.cliente.nome}
        """


class Historico:
    def __init__(self):
        self._transacoes = []

    @property
    def transacoes(self):
        return self._transacoes

    def adicionar_transacao(self, transacao):
        self._transacoes.append(
            {
                "tipo": transacao.__class__.__name__,
                "valor": transacao.valor,
                "data": datetime.now().strftime("%d-%m-%Y, %H:%M:%s"),
            }
        )


class Transacao(ABC):
    @property
    @abstractproperty
    def valor(self):
        pass
    
    @abstractmethod
    def registrar(self, conta):
        pass


class Deposito(Transacao):
    _valor: float

    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor
    
    def registrar(self, conta):
        sucesso_transacao = conta.depositar(self.valor)

        if sucesso_transacao:
            conta.historico.adicionar_transacao(self)


class Saque(Transacao):
    _valor: float

    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor
    
    def registrar(self, conta):
        sucesso_transacao = conta.sacar(self.valor)

        if sucesso_transacao:
            conta.historico.adicionar_transacao(self)


class Cliente:
    endereco: str

    def __init__(self, endereco):
        self.endereco = endereco
        self.contas = []

    def __str__(self):
        return f"Endereço: {self.endereco}"

    def realizar_transacao(self, conta, transacao):
        transacao.registrar(conta)

    def adicionar_conta(self, conta):
        self.contas.append(conta)


class PessoaFisica(Cliente):
    cpf: int
    nome: str
    data_nascimento: date

    def __init__(self, cpf, nome, data_nascimento, endereco):
        super().__init__(endereco)
        self.cpf = cpf
        self.nome = nome
        self.data_nascimento = data_nascimento

    def __str__(self):
        return f"""CPF: {self.cpf} \n Nome: {self.nome} \n Data de Nascimento: {self.data_nascimento}\n Endereço: {self.endereco}
        """


#Registrando dados de clientes
cliente1 = Cliente("Rua Vistosa, 123, Coqueiro, Caieiras - SP")
dados_cliente1 = PessoaFisica(12345678910, "Lucas", date(year=2001, month=12, day=3), cliente1.endereco)
#print(dados_cliente1)

cliente2 = Cliente("Avenida Formosa, 456, Laranjal, São Paulo - SP")
dados_cliente2 = PessoaFisica(10987654321, "Gabriel", date(year=2002, month=11, day=4), cliente2.endereco)
#print(dados_cliente2)

#Criando contas a partir dos clientes registrados
conta1_cliente1 = Conta.nova_conta(1, "100", dados_cliente1.nome)
cliente1.adicionar_conta(conta1_cliente1)
print(cliente1.contas)

conta1_cliente2 = Conta.nova_conta(2, "100", dados_cliente2.nome)
cliente2.adicionar_conta(conta1_cliente2)
#print(conta1_cliente2)

#Realizando operações dentro de cada conta
conta1_cliente1.depositar(100)
#print(conta1_cliente1.saldo)