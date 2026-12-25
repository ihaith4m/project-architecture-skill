<form method="post" action="{{ $customer->exists ? route('customers.update', $customer) : route('customers.store') }}">
    @csrf
    @if ($customer->exists) @method('PUT') @endif
    <label>Name <input name="name" value="{{ old('name', $customer->name) }}"></label>
    @error('name') <p>{{ $message }}</p> @enderror
    <label>Email <input name="email" type="email" value="{{ old('email', $customer->email) }}"></label>
    @error('email') <p>{{ $message }}</p> @enderror
    <button>Save</button>
</form>
